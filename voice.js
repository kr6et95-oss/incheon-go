// INCHEON GO! — 미추 목소리 (대사 읽어 주기)
// ---------------------------------------------------------------------------
// 브라우저에 들어 있는 한국어 음성(Web Speech API)으로 이야기 대사와 문제를 읽어 줍니다.
//   · 엣지의 '자연 음성(Natural)'이나 크롬의 '구글 한국어' 음성이 있으면 그것부터 고릅니다.
//   · 인물마다 높낮이와 빠르기를 조금씩 바꿔 누가 말하는지 구별되게 합니다.
//   · 소리는 기기 밖으로 보내지 않습니다. 설정은 이 기기에만 저장돼요.
// app.js 가 보내는 'incheon-go:story-line' / 'incheon-go:story-end' 신호를 듣습니다.
// ---------------------------------------------------------------------------
(() => {
  const synth = window.speechSynthesis;
  const KEY = "incheonGo.voice";
  const $ = (s, r = document) => r.querySelector(s);
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } };
  // ui: 읽어 주기 버튼을 화면에 보일지 (소리 설정 메뉴에서 바꿈). 처음엔 숨김, 예전에 자동 읽기를 켜 둔 사람은 보임.
  const saved = load();
  const settings = Object.assign({ auto: false, ui: saved.auto === true }, saved);
  // 예전에 읽어 주기를 직접 켜 둔 기기는 그 선택을 그대로 따라요. (예전에는 목소리 크기만 바꿔도 ui/auto:false 가
  //  함께 저장됐으므로, false 만 있는 것은 '직접 끔'으로 보지 않아요. 처음엔 원래 꺼져 있었어요.)
  // chosen 을 false 로도 꼭 적어 두어야, 소리 크기만 바꾼 뒤에도 학년 기본값이 살아 있어요.
  if (typeof settings.chosen !== "boolean") settings.chosen = saved.auto === true || saved.ui === true;
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(settings)); } catch { /* 저장이 안 돼도 이번 접속에서는 돼요 */ } };
  const supported = Boolean(synth && window.SpeechSynthesisUtterance);
  // 초등 3~4학년은 처음부터 읽어 주기(버튼 + 자동 읽기)가 켜져 있어요. 직접 켜고 끄면(chosen) 그 선택을 따릅니다.
  const youngDefault = () => !settings.chosen && window.incheonGo?.getGrade?.() === "e34";
  const uiOn = () => Boolean(settings.ui) || youngDefault();
  const autoOn = () => Boolean(settings.auto) || youngDefault();
  // 직접 바꾸기 전에, 지금 보이는 상태를 그대로 적어 두고 '직접 골랐음'으로 표시해요.
  const choose = () => { if (!settings.chosen) { settings.ui = uiOn(); settings.auto = autoOn(); settings.chosen = true; } };

  // ── 음성 고르기 ───────────────────────────────────────────────────────
  let voices = [];
  const rank = (v) => {
    const n = `${v.name} ${v.voiceURI}`;
    if (/natural|online|neural/i.test(n)) return 0;   // 엣지 자연 음성
    if (/google/i.test(n)) return 1;                  // 크롬 구글 음성
    if (/yuna|sora|minsu|jian/i.test(n)) return 2;    // 애플 기기 음성
    return 3;
  };
  const isMale = (v) => /injoon|hyunsu|minsu|bongjin|gookmin|male|남/i.test(`${v.name}`);
  function refreshVoices() {
    voices = (synth?.getVoices() || []).filter((v) => /^ko/i.test(v.lang)).sort((a, b) => rank(a) - rank(b));
  }
  refreshVoices();
  synth?.addEventListener?.("voiceschanged", refreshVoices);
  const female = () => voices.find((v) => !isMale(v)) || voices[0];
  const male = () => voices.find(isMale) || female();

  // 인물별 목소리: [남성 음성 여부, 높낮이, 빠르기]
  // 자연 음성은 높낮이를 크게 바꾸면 어색해지므로, 그때는 변화 폭을 줄입니다.
  const CAST = {
    michu: [false, 1.18, 1.04], halmae: [false, 0.86, 0.9], dori: [true, 1.25, 1.08], aran: [false, 1.16, 1.03],
    keeper: [true, 0.88, 0.93], mother: [false, 0.98, 0.95],
  };
  function profileFor(who, name) {
    if (CAST[who]) return CAST[who];
    const n = `${who} ${name}`;
    if (/할머니|할매|어머니|아주머니|엄마|해설사|선생님|복례|순이|딸|손녀|공무원|학예사|안내원|여행자/.test(n)) {
      if (/할머니/.test(n)) return [false, 0.86, 0.9];
      if (/어린|아이|손녀|소녀|딸/.test(n) && !/어른이 된|스무 살/.test(n)) return [false, 1.25, 1.05];
      return [false, 1.0, 0.98];
    }
    if (/할아버지|노인|늙은/.test(n)) return [true, 0.8, 0.88];
    if (/소년|아이|손주|학생|꼬마/.test(n)) return [true, 1.28, 1.06];
    if (/안개/.test(n)) return [false, 0.7, 0.82];
    if (/군사|아저씨|선장|기술자|감독|석공|일꾼|농부|상인|아전|제관|산지기|지도자|뱃사공|주민|신자|선교사|주인|구경꾼|책지기|어부|정원사|설계자|직원|마을 사람/.test(n)) return [true, 0.95, 0.97];
    return [false, 1.05, 1.0];
  }

  // 읽기 좋게 다듬기: 괄호 속 무대 설명, 이모지, 말줄임표 정리
  function clean(text) {
    return String(text || "")
      .replace(/^\([^)]*\)\s*/, "")
      .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}✦★☆▶↻]/gu, "")
      .replace(/…+/g, ", ")
      .replace(/~/g, "")
      .replace(/\s+/g, " ")
      .trim();
  }

  let speakingToken = 0;
  function speak(text, { who = "", name = "" } = {}) {
    if (!supported) return;
    refreshVoices();
    const words = clean(text);
    synth.cancel();
    if (!words || voices.length === 0) return;
    const [wantMale, pitch, rate] = profileFor(who, name);
    const voice = wantMale ? male() : female();
    const natural = voice && rank(voice) === 0;
    const u = new SpeechSynthesisUtterance(words);
    u.lang = "ko-KR";
    if (voice) u.voice = voice;
    // 자연 음성은 기본 높낮이가 이미 자연스러우니 조금만 바꿉니다.
    u.pitch = natural ? 1 + (pitch - 1) * 0.5 : pitch;
    u.rate = natural ? 1 + (rate - 1) * 0.6 : rate;
    u.volume = Math.max(0, Math.min(1, Number(settings.vol ?? 1) * (window.IncheonSound?.outsideLevel ?? 1)));
    const token = ++speakingToken;
    u.onend = () => { if (token === speakingToken) setButtons(false); };
    u.onerror = () => { if (token === speakingToken) setButtons(false); };
    // 크롬은 cancel 직후 바로 speak 하면 가끔 무시해서 한 박자 쉽니다.
    window.setTimeout(() => { if (token === speakingToken) { synth.speak(u); setButtons(true); } }, 60);
  }
  function stop() { speakingToken++; synth?.cancel(); setButtons(false); }

  // ── 안내 방송: 한국어 다음에 영어·중국어·일본어까지 이어서 (열차·버스·건널목) ─────────────
  // lines: [{ lang: "ko"|"en"|"zh"|"ja", say: 읽을 말, show: 자막 }]. 그 나라 말 음성이 없는 기기에서는 엉뚱한 목소리로 읽지 않고, 자막만 읽을 만큼 보여 준 뒤 넘어가요.
  const LANG = { ko: "ko-KR", en: "en-US", zh: "zh-CN", ja: "ja-JP" };
  const voiceOf = (lang) => { if (lang === "ko") return female(); const all = (synth?.getVoices() || []).filter((v) => v.lang.toLowerCase().replace("_", "-").startsWith(lang)), want = LANG[lang].toLowerCase(), girl = /female|zira|jenny|aria|samantha|ava|xiaoxiao|huihui|tingting|ting-ting|nanami|haruka|kyoko|google/i; return all.sort((a, b) => (b.lang.toLowerCase().replace("_", "-") === want) - (a.lang.toLowerCase().replace("_", "-") === want) || rank(a) - rank(b) || girl.test(b.name) - girl.test(a.name))[0] || null; };
  function announce(lines, { quiet = false, onLine = null, rate = 0.97 } = {}) {
    refreshVoices(); synth?.cancel(); const token = ++speakingToken, live = () => token === speakingToken, list = (lines || []).filter((q) => q?.say); let k = -1;
    const next = () => {
      if (!live()) { onLine?.(null, k); return; } const q = list[++k]; onLine?.(q || null, k); if (!q) return;
      const v = supported && !quiet ? voiceOf(q.lang) : null, wait = Math.max(1500, q.say.length * (q.lang === "en" ? 62 : q.lang === "ko" ? 150 : 190)); let moved = false; const go = () => { if (!moved) { moved = true; setTimeout(next, 240); } };
      if (!v) { setTimeout(go, wait); return; }
      const u = new SpeechSynthesisUtterance(q.say); u.lang = v.lang || LANG[q.lang]; u.voice = v; u.rate = rate; u.pitch = 1; u.volume = Math.max(0, Math.min(1, Number(settings.vol ?? 1) * (window.IncheonSound?.outsideLevel ?? 1))); u.onend = u.onerror = go; setTimeout(go, wait * 2.2 + 3000);   // 끝났다는 신호가 안 오는 기기도 있어서 넉넉히 기다린 뒤 넘어가요
      synth.speak(u);
    };
    setTimeout(next, 60); return () => { if (live()) { stop(); onLine?.(null, k); } };
  }

  // ── 이야기 상자 ───────────────────────────────────────────────────────
  let lastLine = null;
  const storyActions = $(".story-actions");
  const storyBtn = document.createElement("button");
  storyBtn.type = "button";
  storyBtn.className = "story-voice";
  storyBtn.title = "대사 읽어 주기";
  storyBtn.setAttribute("aria-label", "대사 읽어 주기");
  const autoBtn = document.createElement("button");
  autoBtn.type = "button";
  autoBtn.className = "story-voice-auto";
  if (supported && storyActions) { storyActions.prepend(autoBtn); storyActions.prepend(storyBtn); }

  function setButtons(speaking) {
    storyBtn.classList.toggle("speaking", speaking);
    storyBtn.textContent = speaking ? "⏹" : "🔈";
    quizBtn.classList.toggle("speaking", speaking);
    quizBtn.textContent = speaking ? "⏹ 그만" : "🔈 읽어 주기";
  }
  function renderAuto() {
    const on = autoOn();
    autoBtn.textContent = on ? "자동 읽기 켬" : "자동 읽기 끔";
    autoBtn.classList.toggle("on", on);
    autoBtn.setAttribute("aria-pressed", String(on));
  }
  storyBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    if (storyBtn.classList.contains("speaking")) { stop(); return; }
    if (lastLine) speak(lastLine.text, lastLine);
  });
  autoBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    choose(); settings.auto = !settings.auto; persist(); renderAuto();
    if (settings.auto && lastLine) speak(lastLine.text, lastLine); else if (!settings.auto) stop();
  });

  window.addEventListener("incheon-go:story-line", (e) => {
    lastLine = e.detail || null;
    applyUi(); renderAuto();   // 학년이 바뀌었을 수 있어서 대사마다 버튼 상태를 맞춰요
    if (uiOn() && autoOn() && lastLine) speak(lastLine.text, lastLine);
    else stop();
  });
  window.addEventListener("incheon-go:story-end", stop);

  // ── 문제 읽기 ────────────────────────────────────────────────────────
  const quizTitle = $("#quiz-title");
  const quizBtn = document.createElement("button");
  quizBtn.type = "button";
  quizBtn.className = "quiz-voice";
  if (supported && quizTitle) quizTitle.after(quizBtn);
  quizBtn.addEventListener("click", () => {
    if (quizBtn.classList.contains("speaking")) { stop(); return; }
    const modal = $("#quiz-modal");
    const question = clean(quizTitle.textContent);
    const choices = [...modal.querySelectorAll(".answer-button, .quiz-answer, [data-answer]")]
      .map((b) => clean(b.textContent).replace(/^[A-D]\s*/, "")).filter(Boolean).slice(0, 6);
    const labels = ["첫째", "둘째", "셋째", "넷째", "다섯째", "여섯째"];
    const text = choices.length ? `${question}. ${choices.map((c, i) => `${labels[i]}, ${c}.`).join(" ")}` : question;
    speak(text, { who: "michu" });
  });
  // 문제 창이 닫히면 멈춥니다.
  const quizModal = $("#quiz-modal");
  if (quizModal) new MutationObserver(() => { if (quizModal.hidden) stop(); else applyUi(); }).observe(quizModal, { attributes: true, attributeFilter: ["hidden"] });

  // 읽어 주기 버튼 보이기/숨기기. 숨기면 자동 읽기도 쉬어요.
  function applyUi() {
    const on = uiOn();
    storyBtn.hidden = autoBtn.hidden = quizBtn.hidden = !on;
    if (!on) stop();
  }
  function setUi(on) { choose(); settings.ui = Boolean(on); persist(); applyUi(); renderAuto(); }
  function setVolume(v) { settings.vol = Math.max(0, Math.min(1, Number(v) || 0)); persist(); }

  renderAuto();
  setButtons(false);
  applyUi();
  if (!supported) { storyBtn.remove(); autoBtn.remove(); quizBtn.remove(); }
  // 다른 파일은 settings.ui / settings.auto 를 읽어요. 학년 기본값까지 반영한 값을 보여 줍니다.
  const view = { get ui() { return uiOn(); }, get auto() { return autoOn(); }, get vol() { return settings.vol; } };
  window.IncheonVoice = { speak, announce, stop, settings: view, setUi, setVolume, supported, get voices() { return voices.map((v) => v.name); } };
})();
