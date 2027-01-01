// INCHEON GO! — 게임 로직
// 지역·랜드마크는 data/world.js, 미션은 data/missions.js 에서 읽습니다.
// 이 파일에는 특정 랜드마크 이름이 들어가지 않습니다.

// 학교 와이파이가 잠깐 끊겨 자료 파일(data/*.js)을 못 받으면, 아무 말 없이 멈추지 않고 '다시 시도' 안내를 보여 줘요.
if (!window.INCHEON_GO_WORLD || !window.INCHEON_GO_MISSIONS) {
  const box = document.getElementById("error");
  if (box) {
    box.querySelector("strong").textContent = "게임 자료를 다 받지 못했어요";
    box.querySelector("p").textContent = "인터넷이 잠깐 끊겼을 수 있어요. '다시 시도'를 눌러 주세요.";
    box.hidden = false;
    box.style.zIndex = "9999";
  }
  throw new Error("인천 GO: data/world.js 또는 data/missions.js 를 불러오지 못했어요");
}
const { places, chapters, landmarks, tourRoute: tourRouteIds } = window.INCHEON_GO_WORLD;
const missions = window.INCHEON_GO_MISSIONS;
const story = window.INCHEON_GO_STORY || {};
const cards = window.INCHEON_GO_CARDS || { themes: {}, art: () => "", imageUrl: (id) => `./assets/cards/${String(id).replace(/[^a-z0-9-]/g, "")}.jpg` };

const INCHEON_BOUNDARY_URL = "https://raw.githubusercontent.com/southkorea/southkorea-maps/master/kostat/2013/json/skorea_provinces_geo_simple.json";
const INCHEON_BOUNDS = [[124.45, 36.72], [127.18, 38.16]];
const STANDARD_BUILDING_FILTER = ["!=", ["get", "hide_3d"], true];
const SAVE_KEY = "incheon-go-save";
const LEGACY_SAVE_KEY = "incheon-go-songdo-progress";
const SAVE_VERSION = 6;
const PROFILES_KEY = "incheon-go-profiles";
// 주소에 ?fieldtest 를 붙이면 지도를 눌러 "내 위치"를 흉내 낼 수 있습니다. (교사용 점검)
const FIELD_TEST = new URLSearchParams(window.location.search).has("fieldtest");
const DEFAULT_CHECKIN_RADIUS_M = 150;

const LEVELS = {
  1: { name: "기초", note: "초등 3~4학년" },
  2: { name: "보통", note: "초등 5~6학년" },
  3: { name: "심화", note: "중·고등학생" },
};
// 문제는 세 단계뿐이라 중학생과 고등학생은 같은 '중·고등학생' 버튼을 씁니다.
// 'high' 는 예전 저장과 이어하기 코드(share.js 의 GRADE_IDS 순서)를 위해 남겨 두고 버튼만 숨겨요.
const GRADES = [
  { id: "e34", label: "초등 3~4학년", level: 1 },
  { id: "e56", label: "초등 5~6학년", level: 2 },
  { id: "mid", label: "중·고등학생", level: 3 },
  { id: "high", label: "중·고등학생", level: 3, hidden: true },
];
// 도전 난이도: 학년 기준보다 한 단계 위(가장 높은 단계는 '심화'). 여기서 한 번에 맞히면 골드 카드에 다가가요.
const getChallengeLevel = () => Math.min(3, (save.player.baseLevel || 2) + 1);

const placeById = new Map(places.map((place) => [place.id, place]));
const chapterById = new Map(chapters.map((chapter) => [chapter.id, chapter]));
const chapterByPlace = new Map(chapters.map((chapter) => [chapter.place, chapter]));
const landmarkById = new Map(landmarks.map((landmark) => [landmark.id, landmark]));
const missionById = new Map(missions.map((mission) => [mission.id, mission]));
const tourRoute = tourRouteIds.map((id) => placeById.get(id)).filter(Boolean);
const overviewPlace = places[0];

const $ = (selector) => document.querySelector(selector);
const placeNav = $("#places");
const loading = $("#loading");
const errorCard = $("#error");
const statusText = $("#status-text");
const coordinates = $("#coordinates");
const zoomValue = $("#zoom-value");
const bearingValue = $("#bearing-value");
const walkHud = $("#walk-hud");
const walkPlace = $("#walk-place");
const tourButton = $("#tour-button");
const colorMapElement = $("#color-map");
const siteMarkerLayer = $("#site-markers");
const landmarkRevealFx = $("#landmark-reveal-fx");
const landmarkSparkles = $("#landmark-sparkles");
const gameIntro = $("#game-intro");
const gradeOptions = $("#grade-options");
const startGameButton = $("#start-game");
const exploreOnlyButton = $("#explore-only");
const missionPanel = $("#mission-panel");
const missionEyebrow = $("#mission-eyebrow");
const missionTitle = $("#mission-title");
const chapterTabs = $("#chapter-tabs");
const missionList = $("#mission-list");
const missionAction = $("#mission-action");
const missionCount = $("#mission-count");
const missionToggle = $("#mission-toggle");
const restoreMeterFill = $("#restore-meter-fill");
const restorePercent = $("#restore-percent");
const levelSelect = $("#level-select");
const levelBadge = $("#level-badge");
const resetProgressButton = $("#reset-progress");
const quizModal = $("#quiz-modal");
const quizCard = $(".quiz-card");
const closeQuizButton = $("#close-quiz");
const quizStep = $("#quiz-step");
const quizIcon = $("#quiz-icon");
const quizTitle = $("#quiz-title");
const quizStory = $("#quiz-story");
const answerOptions = $("#answer-options");
const quizFeedback = $("#quiz-feedback");
const quizExplain = $("#quiz-explain");
const quizWords = $("#quiz-words");
const quizSource = $("#quiz-source");
const fieldHud = $("#field-hud");
const fieldTitle = $("#field-title");
const fieldDetail = $("#field-detail");
const fieldLocateButton = $("#field-locate");
const modeSwitchButton = $("#mode-switch");
const albumButton = $("#album-button");
const albumCount = $("#album-count");
const albumModal = $("#album-modal");
const albumTitle = $("#album-title");
const albumKicker = $("#album-kicker");
const albumSummary = $("#album-summary");
const albumGrid = $("#album-grid");
const albumDetail = $("#album-detail");
const explorerNameInput = $("#explorer-name");
const explorerList = $("#explorer-list");
const storyBox = $("#story-box");
const storyPortrait = $("#story-portrait");
const storyName = $("#story-name");
const storyRole = $("#story-role");
const storyText = $("#story-text");
const storyNextButton = $("#story-next");
const storySkipButton = $("#story-skip");
const quizEra = $("#quiz-era");
const restoreToast = $("#restore-toast");
const restoreToastTitle = restoreToast.querySelector("b");
const restoreToastDetail = restoreToast.querySelector("small");

// ---------------------------------------------------------------------------
// 저장
// ---------------------------------------------------------------------------
// 탐험대원(프로필): 같은 기기를 여러 학생이 써도 진행 상황과 카드가 섞이지 않습니다.
// 이름은 이 기기의 브라우저에만 저장됩니다.
function loadProfiles() {
  try {
    const stored = JSON.parse(localStorage.getItem(PROFILES_KEY));
    if (stored && Array.isArray(stored.list) && stored.list.length > 0) {
      if (!stored.list.some((profile) => profile.id === stored.current)) stored.current = stored.list[0].id;
      return stored;
    }
  } catch {
    // 아래 기본값을 씁니다.
  }
  return { current: "p1", list: [{ id: "p1", name: "" }] };
}

const profiles = loadProfiles();
const getCurrentProfile = () => profiles.list.find((profile) => profile.id === profiles.current) || profiles.list[0];
// 첫 번째 대원(p1)은 예전 버전의 저장 자리를 그대로 이어 씁니다.
const getSaveKey = (profileId) => (profileId === "p1" ? SAVE_KEY : `${SAVE_KEY}:${profileId}`);

function persistProfiles() {
  if (FIELD_TEST) return;   // ?fieldtest 로 열면 이 기기 기록을 바꾸지 않아요
  try {
    localStorage.setItem(PROFILES_KEY, JSON.stringify(profiles));
  } catch {
    // 저장 실패는 무시합니다.
  }
}

// 지도 탐험(map)과 현장 탐험(field)은 진행 상황을 따로 저장합니다.
const save = loadSave(getSaveKey(profiles.current));
const completedByMode = { map: new Set(save.completed), field: new Set(save.completedField) };
let gameMode = save.mode;
let completedMissionIds = completedByMode[gameMode];

// 이어하기 코드로 받은 기록(incoming)을 이 기기의 기록(local)과 합쳐요: 푼 미션·별·본 이야기·칭호는 둘을 모두 더하고,
// 오답 노트·푼 기록·나의 불씨는 이 기기 것을 남기고, 학년·모드·지역 같은 설정은 가져온 코드 것을 따라요.
function mergeSaves(local, incoming) {
  const union = (a, b) => [...new Set([...(Array.isArray(a) ? a : []), ...(Array.isArray(b) ? b : [])])];
  const merged = { ...incoming };
  for (const key of ["completed", "completedField", "perfect", "gold", "storySeen", "badges"]) merged[key] = union(local[key], incoming[key]);
  if (local.wrongNotes && typeof local.wrongNotes === "object") merged.wrongNotes = { ...(incoming.wrongNotes || {}), ...local.wrongNotes };
  if (Array.isArray(local.history)) {
    const seenAt = new Set(local.history.map((r) => `${r.id}@${r.at}`));
    merged.history = [...local.history, ...(Array.isArray(incoming.history) ? incoming.history.filter((r) => !seenAt.has(`${r.id}@${r.at}`)) : [])]
      .sort((x, y) => (x.at || 0) - (y.at || 0)).slice(-300);
  }
  if (local.myEmber) merged.myEmber = local.myEmber;   // 이 기기에서 아이가 고쳐 쓴 글을 옛 코드가 덮지 않게
  if (local.player && typeof local.player === "object") merged.player = { ...local.player, ...(incoming.player || {}) };
  if (typeof local.title === "string" && !incoming.title) merged.title = local.title;
  if (Number.isFinite(local.recovered) || Number.isFinite(incoming.recovered)) merged.recovered = Math.max(local.recovered || 0, incoming.recovered || 0);
  return merged;
}

function loadSave(saveKey = SAVE_KEY) {
  const fresh = {
    version: SAVE_VERSION,
    mode: "map",
    completed: [],
    completedField: [],
    storySeen: [],
    perfect: [],
    gold: [],      // 도전 난이도(학년보다 한 단계 위, 예전에는 '심화')에서 한 번에 맞힌 미션 (별 3개·골드 카드용)
    chapter: chapters[0].id,
    player: { grade: null, baseLevel: 2, level: 2, mode: "auto", recent: [] },
    history: [],
  };
  try {
    const raw = localStorage.getItem(saveKey);
    if (raw) {
      const saved = JSON.parse(raw);
      if (saved && typeof saved === "object") {
        if (Array.isArray(saved.completed)) {
          fresh.completed = saved.completed.filter((id) => missionById.has(id));
        }
        if (Array.isArray(saved.completedField)) {
          fresh.completedField = saved.completedField.filter((id) => missionById.has(id));
        }
        if (saved.mode === "field") fresh.mode = "field";
        if (Array.isArray(saved.perfect)) fresh.perfect = saved.perfect.filter((id) => missionById.has(id));
        if (Array.isArray(saved.gold)) fresh.gold = saved.gold.filter((id) => missionById.has(id));
        if (saved.wrongNotes && typeof saved.wrongNotes === "object") {
          fresh.wrongNotes = Object.fromEntries(Object.entries(saved.wrongNotes).filter(([id]) => missionById.has(id)));
        }
        if (Number.isFinite(saved.recovered)) fresh.recovered = saved.recovered;
        if (Array.isArray(saved.badges)) fresh.badges = saved.badges.filter((id) => typeof id === "string");
        if (typeof saved.title === "string") fresh.title = saved.title;
        // 여섯 번째 불씨: 학생이 가족에게 들은 이야기. 이 기기에만 저장하고 어디로도 보내지 않습니다.
        if (saved.myEmber && typeof saved.myEmber.text === "string") fresh.myEmber = { text: saved.myEmber.text.slice(0, 200), from: String(saved.myEmber.from || "").slice(0, 12), when: String(saved.myEmber.when || "").slice(0, 20), where: String(saved.myEmber.where || "").slice(0, 20), at: Number(saved.myEmber.at) || 0 };
        if (Array.isArray(saved.storySeen)) fresh.storySeen = saved.storySeen.filter((key) => typeof key === "string");
        if (chapterById.has(saved.chapter)) fresh.chapter = saved.chapter;
        if (saved.player && typeof saved.player === "object") {
          const player = saved.player;
          if (GRADES.some((grade) => grade.id === player.grade)) fresh.player.grade = player.grade;
          if (LEVELS[player.baseLevel]) fresh.player.baseLevel = player.baseLevel;
          if (LEVELS[player.level]) fresh.player.level = player.level;
          if (player.mode === "auto" || LEVELS[player.mode]) fresh.player.mode = player.mode;
          if (Array.isArray(player.recent)) fresh.player.recent = player.recent.filter(Number.isFinite).slice(-6);
        }
        if (Array.isArray(saved.history)) fresh.history = saved.history.slice(-300);
      }
      return fresh;
    }

    // 이전 버전(송도만 있던 초안)의 진행 상황을 그대로 이어받습니다.
    if (saveKey !== SAVE_KEY) return fresh;
    const legacyRaw = localStorage.getItem(LEGACY_SAVE_KEY);
    if (!legacyRaw) return fresh;
    try {
      const legacy = JSON.parse(legacyRaw);
      if (legacy && typeof legacy === "object" && Array.isArray(legacy.completed)) {
        fresh.completed = legacy.completed.filter((id) => missionById.has(id));
        return fresh;
      }
    } catch {
      // 가장 처음 버전은 숫자 하나만 저장했습니다.
    }
    const legacyProgress = Math.max(0, Math.min(5, Number(legacyRaw) || 0));
    const order = ["songdo-bridge", "songdo-water", "songdo-land"];
    fresh.completed = order.slice(0, Math.min(3, legacyProgress));
    if (legacyProgress >= 4) fresh.completed.push("gtower-ifez", "gtower-floors");
    if (legacyProgress >= 5) fresh.completed.push("tribowl-symbols", "tribowl-structure");
    fresh.completed = fresh.completed.filter((id) => missionById.has(id));
  } catch {
    // 저장소를 쓸 수 없어도 이번 접속 동안은 정상적으로 플레이할 수 있습니다.
  }
  return fresh;
}

function persist() {
  save.mode = gameMode;
  save.completed = [...completedByMode.map];
  save.completedField = [...completedByMode.field];
  // 선생님 점검 모드(?fieldtest)는 위치를 지도에서 정하는 연습이라, 기록을 저장하지 않아요(학생이 써도 현장 방문 별·레인보우를 얻지 못하게).
  if (FIELD_TEST) return;
  try {
    localStorage.setItem(getSaveKey(profiles.current), JSON.stringify(save));
  } catch {
    // 저장 실패는 무시합니다.
  }
}

// ---------------------------------------------------------------------------
// 진행 상태 계산
// ---------------------------------------------------------------------------
let missionFilter = "all"; // 미션 목록 보기: all | games | events
const GAME_KINDS = {
  order: { icon: "🧭", name: "연표 잇기" }, map: { icon: "🗺️", name: "지도 탐정" }, match: { icon: "🃏", name: "카드 짝 맞추기" },
  sort: { icon: "🗂️", name: "분류하기" }, ox: { icon: "⭕", name: "O/X" }, spot: { icon: "🔍", name: "그림 속 찾기" },
  beacon: { icon: "🗼", name: "등대 불빛 게임" }, word: { icon: "🔤", name: "글자 퍼즐" }, puzzle: { icon: "🧩", name: "그림 조각 퍼즐" }, year: { icon: "🔐", name: "연도 금고" },
};
let currentMode = "overview";
let currentPlace = overviewPlace;
let activeChapterId = save.chapter;
let tourRunning = false;
let tourTimer = null;
let mapReady = false;
let colorMapReady = false;
let quizState = null;
let pendingLandmarkCelebration = null;
let landmarkRevealActive = false;
let landmarkRevealTimer = null;
let landmarkRevealCenter = landmarks[0]?.center || overviewPlace.center;
let toastTimer = null;
let resetArmedTimer = null;
let fieldPosition = null; // { center: [lng, lat], accuracy } — 저장하거나 밖으로 보내지 않습니다.
let fieldError = null;
let fieldWatchId = null;
let fieldRangeSignature = "";
const pressedKeys = new Set();

const isMissionComplete = (id) => completedMissionIds.has(id);
const isMissionUnlocked = (mission) => isAnniversary(mission) || (mission.requires || []).every(isMissionComplete);
const getActiveChapter = () => chapterById.get(activeChapterId) || chapters[0];
const getChapterMissions = (chapterId) => missions.filter((mission) => mission.chapter === chapterId);
const getAreaMissions = (chapterId) => getChapterMissions(chapterId).filter((mission) => !mission.landmark && mission.required);
const getLandmarkRequired = (landmarkId) => missions.filter((mission) => mission.landmark === landmarkId && mission.required);
const getChapterLandmarks = (chapterId) => landmarks.filter((landmark) => landmark.chapter === chapterId);

function countComplete(list) {
  return list.filter((mission) => isMissionComplete(mission.id)).length;
}

function getAreaCompletedCount(chapterId) {
  return countComplete(getAreaMissions(chapterId));
}

function isAreaRestored(chapterId) {
  const area = getAreaMissions(chapterId);
  return area.length > 0 && countComplete(area) === area.length;
}

function isLandmarkRestored(landmarkId) {
  const required = getLandmarkRequired(landmarkId);
  return required.length > 0 && countComplete(required) === required.length;
}

function getProgress(list) {
  const required = list.filter((mission) => mission.required);
  const bonus = list.filter((mission) => !mission.required);
  return {
    complete: countComplete(required),
    total: required.length,
    bonusComplete: countComplete(bonus),
    bonusTotal: bonus.length,
  };
}

function toPercent({ complete, total }) {
  return total ? Math.round((complete / total) * 100) : 0;
}

function isChapterComplete(chapterId) {
  const progress = getProgress(getChapterMissions(chapterId));
  return progress.total > 0 && progress.complete === progress.total;
}

function getNextRequiredMission(chapterId) {
  return getChapterMissions(chapterId).find(
    (mission) => mission.required && !isMissionComplete(mission.id) && isMissionUnlocked(mission)
  );
}

// 아직 못 얻은 카드: 지금 풀 수 있는 다음 미션을 찾습니다.
// 이 랜드마크 미션이 아직 잠겨 있으면, 먼저 풀어야 하는 앞 미션(다른 장소일 수도 있어요)을 따라가 찾아요.
function findNextStepFor(mission, seen = new Set()) {
  if (!mission || seen.has(mission.id) || isMissionComplete(mission.id)) return null;
  seen.add(mission.id);
  if (isMissionUnlocked(mission)) return mission;
  for (const id of mission.requires || []) {
    const step = findNextStepFor(missionById.get(id), seen);
    if (step) return step;
  }
  return null;
}
function getCardNextStep(landmarkId) {
  const seen = new Set();
  for (const mission of getLandmarkRequired(landmarkId)) {
    const step = findNextStepFor(mission, seen);
    if (step) return step;
  }
  return null;
}
function lockedProgress(landmark) {
  const required = getLandmarkRequired(landmark.id);
  const done = countComplete(required);
  const chapter = chapterById.get(landmark.chapter);
  return done > 0 ? `미션 ${done}/${required.length} · 조금만 더!` : `${chapter.name}에서 찾을 수 있어요`;
}

function getNextLandmarkMission(landmarkId) {
  return missions.find(
    (mission) => mission.landmark === landmarkId && !isMissionComplete(mission.id) && isMissionUnlocked(mission)
  );
}

// 오늘의 코스: 한 지역은 한 번에 끝내기엔 길어서, 다음에 되살릴 랜드마크 3곳을 오늘의 목표로 보여 줘요.
// 시작 버튼 아래에 이름만 보여 주고, 3곳을 다 되살리면 미추가 "쉬어 가도 좋아"라고 알려 줍니다.
// 이번 접속에서만 기억해요(저장하지 않음). 지도 탐험에서만: 현장 탐험은 실제 거리가 멀 수 있어 선생님 계획을 따라요.
let todayCourse = null; // { ids: [랜드마크 id …], done }
function getCourseLandmarks(chapterId) {
  const ids = [];
  if (gameMode !== "map") return ids;
  for (const mission of getChapterMissions(chapterId)) {
    if (!mission.required || !mission.landmark || isMissionComplete(mission.id) || ids.includes(mission.landmark)) continue;
    ids.push(mission.landmark);
    if (ids.length === 3) break;
  }
  return ids;
}

// ---------------------------------------------------------------------------
// 난이도 (학년 입력 + 풀이 결과에 따른 자동 조정)
// ---------------------------------------------------------------------------
function getEffectiveLevel() {
  const { mode, level } = save.player;
  return mode === "auto" ? level : mode;
}

function setGrade(gradeId) {
  const grade = GRADES.find((item) => item.id === gradeId);
  if (!grade) return;
  save.player.grade = grade.id;
  save.player.baseLevel = grade.level;
  save.player.level = grade.level;
  save.player.recent = [];
  persist();
  renderGradeOptions();
  renderLevelUI();
}

// 최근 풀이를 보고 난이도를 한 단계 올리거나 내립니다. 학년 기준에서 ±1 단계까지만 움직입니다.
//   올림: 최근 3문제를 모두 첫 시도에 맞힘
//   내림: 최근 2문제를 모두 두 번 이상 틀림, 또는 최근 4문제 중 3문제에서 오답
function adaptLevel(wrongCount) {
  const player = save.player;
  player.recent = [...player.recent, wrongCount].slice(-4);
  if (player.mode !== "auto") return null;

  const recent = player.recent;
  const minLevel = Math.max(1, player.baseLevel - 1);
  const maxLevel = Math.min(3, player.baseLevel + 1);
  const lastThree = recent.slice(-3);
  const lastTwo = recent.slice(-2);
  let change = null;

  if (lastThree.length === 3 && lastThree.every((wrong) => wrong === 0) && player.level < maxLevel) {
    player.level += 1;
    change = "up";
  } else if (
    player.level > minLevel &&
    ((lastTwo.length === 2 && lastTwo.every((wrong) => wrong >= 2)) ||
      (recent.length === 4 && recent.filter((wrong) => wrong >= 1).length >= 3))
  ) {
    player.level -= 1;
    change = "down";
  }
  if (change) player.recent = [];
  return change;
}

function renderGradeOptions() {
  // 예전에 '고등학생'(high)을 고른 대원은 '중·고등학생' 버튼이 켜져 보여요. 저장된 값은 그대로 둡니다.
  const shown = save.player.grade === "high" ? "mid" : save.player.grade;
  gradeOptions.innerHTML = GRADES.filter((grade) => !grade.hidden).map((grade) => `
    <button class="grade-button ${shown === grade.id ? "active" : ""}" data-grade="${grade.id}" type="button">
      ${grade.label}
    </button>
  `).join("");
  // 학년을 안 골랐을 때도 눌리게 두고(눌러도 아무 일 없는 단추는 아이가 헷갈려요), 누르면 학년부터 고르라고 알려 줘요
  startGameButton.disabled = false;
  startGameButton.classList.toggle("need-grade", !save.player.grade);
  startGameButton.setAttribute("aria-disabled", String(!save.player.grade));
}

function renderLevelUI() {
  const level = getEffectiveLevel();
  levelSelect.value = String(save.player.mode);
  levelBadge.textContent = `${LEVELS[level].name}`;
  levelBadge.title = `현재 문제 난이도: ${LEVELS[level].name} (${LEVELS[level].note})`;
}

// ---------------------------------------------------------------------------
// 탐험대원 고르기 (시작 화면)
// ---------------------------------------------------------------------------
function hasAnyProgress() {
  return completedByMode.map.size > 0 || completedByMode.field.size > 0;
}

// 다른 대원의 저장을 불러와 화면 전체에 적용합니다.
function switchProfile(profileId) {
  if (!profiles.list.some((profile) => profile.id === profileId)) return;
  profiles.current = profileId;
  persistProfiles();
  const loaded = loadSave(getSaveKey(profileId));
  Object.keys(save).forEach((key) => delete save[key]);
  Object.assign(save, loaded);
  completedByMode.map = new Set(save.completed);
  completedByMode.field = new Set(save.completedField);
  gameMode = save.mode;
  completedMissionIds = completedByMode[gameMode];
  activeChapterId = save.chapter;
  // 게임 중에 대원을 바꾸면(이어하기 코드 불러오기 포함) 위치 찾기도 그 대원의 모드에 맞춰 켜고 꺼요.
  if (gameMode === "field" && document.body.classList.contains("game-active")) startFieldTracking(); else stopFieldTracking();
  renderExplorerUI();
  renderModeUI();
  renderGradeOptions();
  renderMissionUI();
  renderFieldHud();
  syncLandmarkStates();
  updateRestorationMask();
  // 게임 중에 대원을 바꿨다면, 그 대원이 놓친 마무리 이야기(불씨)를 이어서 보여 줘요
  if (document.body.classList.contains("game-active")) window.setTimeout(function retry() {
    const modalOpen = [...document.querySelectorAll(".quiz-modal, .album-modal")].some((m) => !m.hidden);
    if (storyState || quizState || sequenceBusy || modalOpen) { if (document.body.classList.contains("game-active")) window.setTimeout(retry, 1500); return; }
    recoverMissedEndings();
  }, 800);
}

function renderExplorerUI() {
  const current = getCurrentProfile();
  if (document.activeElement !== explorerNameInput) explorerNameInput.value = current.name;
  const named = profiles.list.filter((profile) => profile.name);
  explorerList.innerHTML = named.length > 1 || (named.length === 1 && named[0].id !== current.id)
    ? named.map((profile) => `
        <button class="explorer-chip ${profile.id === current.id ? "active" : ""}" data-profile="${profile.id}" type="button">${escapeHtml(profile.name)}</button>
      `).join("")
    : "";
}

// 낱말 풀이 (data/glossary.js): 문제와 '알아두기'에 나온 어려운 낱말을 밑에 짧게 풀어 줍니다.
// 풀이가 정답과 같은 말을 담고 있으면(= 정답을 알려 주게 되면) 그 낱말은 보여 주지 않아요.
const GLOSSARY = window.INCHEON_GO_GLOSSARY || {};
const GLOSSARY_TERMS = Object.keys(GLOSSARY).sort((a, b) => b.length - a.length);
const GLOSS_STOP = new Set(["조선", "고려", "시대", "사람", "나라", "옛날", "지금", "있는", "하는", "하던", "있던", "있게", "다른"]);
function glossTokens(text) {
  return new Set(String(text || "").replace(/[^\p{L}\p{N}\s]/gu, " ").split(/\s+/)
    .map((w) => w.replace(/(으로|에서|에는|이에요|예요|은|는|이|가|을|를|에|의|도|로|와|과|만)$/, ""))
    .filter((w) => w.length >= 2 && !GLOSS_STOP.has(w)));
}
function findGlossary(text, { avoid = "", skip = [], max = 2 } = {}) {
  const avoidTokens = glossTokens(avoid);
  const taken = [];
  const found = [];
  for (const term of GLOSSARY_TERMS) {
    if (found.length >= max) break;
    const at = text.indexOf(term);
    if (at < 0 || taken.some(([a, b]) => at < b && at + term.length > a)) continue;
    taken.push([at, at + term.length]);
    if (skip.includes(term)) continue;
    // "~는 무슨 뜻일까요?", "~는 무엇을 하던 곳일까요?" 같은 문제는 풀이가 곧 정답이라 숨겨요.
    if (/뜻|무엇을 하(던|는) 곳|어떤 (곳|책|건물|사람|집)일까/.test(text)) continue;
    if ([...glossTokens(GLOSSARY[term])].some((w) => avoidTokens.has(w))) continue;
    found.push([at, term]);
  }
  return found.sort((a, b) => a[0] - b[0]).map(([, term]) => term);
}
const glossaryHtml = (terms) => terms.map((t) => `<span><b>${escapeHtml(t)}</b>${escapeHtml(GLOSSARY[t])}</span>`).join("");

function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
}

// 입력한 이름으로 탐험대원을 정합니다. 같은 이름이 있으면 그 대원을 이어서, 없으면 새로 만듭니다.
function commitExplorerName() {
  const name = explorerNameInput.value.trim().slice(0, 12);
  const current = getCurrentProfile();
  if (!name || name === current.name) return;
  const existing = profiles.list.find((profile) => profile.name === name);
  if (existing) {
    switchProfile(existing.id);
    return;
  }
  if (!current.name && !hasAnyProgress()) {
    current.name = name;
    persistProfiles();
    renderExplorerUI();
    return;
  }
  // 이름 없이 진행한 기록이 있으면 그 기록에 이름을 붙이고, 아니면 새 대원을 만듭니다.
  if (!current.name) {
    current.name = name;
    persistProfiles();
    renderExplorerUI();
    return;
  }
  // 새 대원은 방금 고른 학년과 탐험 방법을 그대로 이어받습니다.
  const chosenGrade = save.player.grade;
  const chosenMode = gameMode;
  const id = `p${Date.now().toString(36)}`;
  profiles.list.push({ id, name });
  switchProfile(id);
  if (chosenGrade) setGrade(chosenGrade);
  if (chosenMode !== gameMode) setGameMode(chosenMode);
}

const sfx = (name, opts) => window.IncheonSound?.play(name, opts);
// 연속으로 한 번에 맞힌 미션 수: 이어질수록 성공 소리가 한 계단씩 높아집니다.
let answerStreak = 0;

// ---------------------------------------------------------------------------
// 랜드마크 카드
// ---------------------------------------------------------------------------
function getCardState(landmark) {
  const required = getLandmarkRequired(landmark.id).map((mission) => mission.id);
  const inMode = (mode) => required.length > 0 && required.every((id) => completedByMode[mode].has(id));
  const visited = inMode("field");
  const owned = visited || inMode("map");
  // master: 필수 미션을 모두 '도전 난이도'(학년보다 한 단계 위)에서 한 번에 맞힘. save.gold 에 적혀요.
  const master = owned && required.every((id) => (save.gold || []).includes(id));
  const perfect = owned && required.every((id) => save.perfect.includes(id) || (save.gold || []).includes(id));
  // 별: ① 랜드마크 해방 ② 필수 미션 모두 한 번에 정답 ③ 현장 방문, 또는 집에서는 도전 난이도로 모두 한 번에 정답
  const stars = owned ? 1 + (perfect ? 1 : 0) + (visited || master ? 1 : 0) : 0;
  // 골드 카드: 별 3개. 예전 규칙(심화 한 번에 정답, 또는 한 번에 정답 + 현장 방문)으로 얻은 골드도 그대로 골드예요.
  const gold = stars === 3;
  // 레인보우 카드(가장 귀한 카드): 현장 방문과 도전 난이도 한 번에 정답을 모두 해낸 카드
  const rainbow = visited && master;
  // 카드 빛깔: 별 1개 브론즈 → 2개 실버 → 3개 골드 (레인보우는 그 위의 특별한 카드)
  const tier = !owned ? "" : rainbow ? "rainbow" : gold ? "gold" : stars === 2 ? "silver" : "bronze";
  return { owned, perfect, visited, stars, gold, master, rainbow, tier };
}

// 카드 뒷면: 미션의 '알아두기'(역사 노트)와 랜드마크 이야기(story.landmarks)를 모아 보여 줍니다.
function renderCardBackHtml(landmark, state) {
  const number = String(landmarks.indexOf(landmark) + 1).padStart(2, "0");
  const chapter = chapterById.get(landmark.chapter);
  const [c1, c2] = cards.themes?.[landmark.chapter] || ["#1f8a8a", "#0d3b4a"];
  const notes = missions.filter((mission) => mission.landmark === landmark.id && mission.explain)
    .map((mission) => `<li>${escapeHtml(mission.explain)}</li>`).join("");
  const lines = (story.landmarks?.[landmark.id] || []).map((line) => {
    const castId = line[2];
    const who = castId ? (story.cast?.[castId] || parseExtra(castId))?.name || "" : "미추";
    const text = fillStory(line[1]).replace(/^\([^)]*\)\s*/, "");
    return `<p><b>${escapeHtml(who)}</b> ${escapeHtml(text)}</p>`;
  }).join("");
  return `
    <div class="lm-card big card-back ${state.gold ? "gold" : ""} ${state.rainbow ? "rainbow" : ""} ${state.tier === "silver" || state.tier === "bronze" ? state.tier : ""}" style="--c1:${c1};--c2:${c2}">
      <span class="card-top"><span>No.${number} · ${chapter.name}</span><span>${state.rainbow ? "RAINBOW" : state.gold ? "GOLD" : state.tier === "silver" ? "SILVER" : state.tier === "bronze" ? "BRONZE" : "BACK"}</span></span>
      <div class="back-head"><b>${escapeHtml(landmark.name)}</b><small>${escapeHtml(landmark.englishName || "")}${landmark.caption ? ` · ${escapeHtml(landmark.caption)}` : ""}</small></div>
      <div class="back-scroll">
        ${notes ? `<h5>📜 역사 노트</h5><ul>${notes}</ul>` : ""}
        ${lines ? `<h5>✦ 그날의 이야기</h5><div class="back-story">${lines}</div>` : ""}
        <div data-field-photo="${landmark.id}"></div>
      </div>
    </div>`;
}

function getGoldCardCount() {
  return landmarks.filter((landmark) => getCardState(landmark).gold).length;
}
function getRainbowCardCount() {
  return landmarks.filter((landmark) => getCardState(landmark).rainbow).length;
}

function getOwnedCardCount() {
  return landmarks.filter((landmark) => getCardState(landmark).owned).length;
}

// 카드 세트(data/sets.js): 주제별로 묶은 카드를 모두 모으면 칭호와 미추의 이야기를 받아요.
const CARD_SETS = (window.INCHEON_GO_SETS || []).filter((set) => set.landmarks.every((id) => landmarkById.has(id)));
const setByLandmark = new Map(CARD_SETS.flatMap((set) => set.landmarks.map((id) => [id, set])));
function getSetProgress(set) {
  const have = set.landmarks.filter((id) => getCardState(landmarkById.get(id)).owned).length;
  return { have, total: set.landmarks.length, done: have === set.landmarks.length };
}
let albumSetFilter = "";
// 폰에서 옆으로 미는 세트 줄: 오른쪽 끝을 흐리게 해 '옆에 더 있어요'를 보여 주고, 끝까지 밀었거나 다 보이면 흐림을 없애요
function markStripEnd(strip) { strip.classList.toggle("at-end", strip.scrollLeft + strip.clientWidth >= strip.scrollWidth - 4); }
document.addEventListener("scroll", (e) => { if (e.target?.classList?.contains("set-strip")) markStripEnd(e.target); }, true);
function setStripHtml() {
  if (!CARD_SETS.length) return "";
  return `<span class="set-strip">${CARD_SETS.map((set) => {
    const p = getSetProgress(set);
    return `<button type="button" class="set-chip ${p.done ? "done" : ""} ${albumSetFilter === set.id ? "on" : ""}" data-set="${set.id}" title="${p.done ? `칭호 [${escapeHtml(set.title)}]` : `다 모으면 칭호 [${escapeHtml(set.title)}]`}">${set.icon} ${escapeHtml(set.name)} <b>${p.have}/${p.total}</b></button>`;
  }).join("")}</span>`;
}

function renderCardHtml(landmark, { big = false, earned = false } = {}) {
  const state = getCardState(landmark);
  const set = setByLandmark.get(landmark.id);
  const setTag = set ? `<em class="set-tag" title="${escapeHtml(set.name)} 세트">${set.icon}</em>` : "";
  const number = String(landmarks.indexOf(landmark) + 1).padStart(2, "0");
  const chapter = chapterById.get(landmark.chapter);
  const [c1, c2] = cards.themes?.[landmark.chapter] || ["#1f8a8a", "#0d3b4a"];
  const tag = big ? "div" : "button";
  if (!state.owned) {
    return `
      <${tag} class="lm-card locked ${big ? "big" : ""}" data-card="${landmark.id}" ${big ? "" : 'type="button"'}>
        <span class="card-top"><span>No.${number}</span><span>${chapter.name}</span></span>
        <span class="card-art">${cards.imageUrl ? `<img class="locked-art" src="${cards.imageUrl(landmark.id)}" alt="" loading="lazy" decoding="async" onerror="this.remove()" /><b class="locked-mark">?</b>` : "?"}${setTag}</span>
        <span class="card-name">???</span>
        <span class="card-sub">${lockedProgress(landmark)}</span>
      </${tag}>`;
  }
  const stars = "★".repeat(state.stars) + `<i>${"★".repeat(3 - state.stars)}</i>`;
  return `
    <${tag} class="lm-card stars-${state.stars} ${state.gold ? "gold" : ""} ${state.tier === "silver" || state.tier === "bronze" ? state.tier : ""} ${state.rainbow ? "rainbow" : ""} ${big ? "big" : ""} ${earned ? "earned" : ""}" data-card="${landmark.id}"
      style="--c1:${c1};--c2:${c2}" ${big ? "" : 'type="button"'}>
      <span class="card-top"><span>No.${number} · ${chapter.name}</span><span class="card-stars">${stars}</span></span>
      <span class="card-art">${cards.art(landmark.id)}${state.rainbow ? '<em class="gold-tag rainbow-tag">RAINBOW</em>' : state.gold ? '<em class="gold-tag">GOLD</em>' : state.tier === "silver" ? '<em class="gold-tag silver-tag">SILVER</em>' : '<em class="gold-tag bronze-tag">BRONZE</em>'}${setTag}</span>
      <span class="card-name">${landmark.name}</span>
      <span class="card-sub">${landmark.caption || landmark.englishName}</span>
    </${tag}>`;
}

function renderAlbumButton({ bump = false } = {}) {
  albumCount.textContent = `${getOwnedCardCount()}/${landmarks.length}`;
  if (!bump) return;
  albumButton.classList.remove("bump");
  void albumButton.offsetWidth;
  albumButton.classList.add("bump");
}

function renderAlbumGrid() {
  const name = getCurrentProfile().name;
  const owned = getOwnedCardCount();
  const totalStars = landmarks.reduce((sum, landmark) => sum + getCardState(landmark).stars, 0);
  albumKicker.textContent = "";
  albumTitle.textContent = name ? `${titleLabel()}${name}의 랜드마크 카드` : "랜드마크 카드 도감";
  const challenge = LEVELS[getChallengeLevel()].name;
  albumSummary.innerHTML = `카드 <b>${owned}/${landmarks.length}</b>장 · 별 <b>${totalStars}/${landmarks.length * 3}</b>개 · <span class="gold-text">골드 카드 <b>${getGoldCardCount()}</b>장</span> · <span class="rainbow-text">레인보우 <b>${getRainbowCardCount()}</b>장</span>
    <details class="album-rules"><summary>ⓘ 별·골드 카드 모으는 법</summary>★ 랜드마크 해방 &nbsp; ★ 필수 미션을 모두 한 번에 정답 &nbsp; ★ 현장에 가거나, '${challenge}' 난이도로 모두 한 번에 정답<br>
    <span class="gold-text">✦ 카드 빛깔: 별 1개 브론즈 → 2개 실버 → 3개 골드</span><br>
    <span class="rainbow-text">🌈 레인보우 카드: 현장에도 가고, '${challenge}' 난이도로도 모두 한 번에 정답</span></details>${setStripHtml()}`;
  requestAnimationFrame(() => albumSummary.querySelectorAll(".set-strip").forEach(markStripEnd));
  const shown = albumSetFilter ? landmarks.filter((landmark) => setByLandmark.get(landmark.id)?.id === albumSetFilter) : landmarks;
  albumGrid.innerHTML = shown.map((landmark) => renderCardHtml(landmark)).join("");
  albumGrid.hidden = false;
  albumDetail.hidden = true;
  albumJournal.hidden = true;
  setAlbumTab("cards");
}

// ---------------------------------------------------------------------------
// 미추의 기억 일지: 지금까지 본 이야기를 지역별로 모아 다시 볼 수 있게 합니다.
// ---------------------------------------------------------------------------
const albumJournal = $("#album-journal");
const albumTabCards = $("#album-tab-cards");
const albumTabJournal = $("#album-tab-journal");

function setAlbumTab(tab) {
  albumTabCards.classList.toggle("active", tab === "cards");
  albumTabJournal.classList.toggle("active", tab === "journal");
  $("#album-tab-notes")?.classList.toggle("active", tab === "notes");
  $("#album-tab-badges")?.classList.toggle("active", tab === "badges");
  $("#album-tab-events")?.classList.toggle("active", tab === "events");
  $("#album-tab-artifacts")?.classList.toggle("active", tab === "artifacts");
}

// ---------------------------------------------------------------------------
// 오답 노트: 틀렸던 퀴즈를 모아 다시 풉니다. 한 번에 맞히면 노트에서 지워져요(기억 회복).
// ---------------------------------------------------------------------------
function renderWrongNotes() {
  const notes = Object.entries(save.wrongNotes || {})
    .map(([id, note]) => ({ mission: missionById.get(id), note }))
    .filter((x) => x.mission && !x.mission.levels?.[1]?.type)
    .sort((a, b) => b.note.at - a.note.at);
  albumKicker.textContent = "";
  albumTitle.textContent = "오답 노트";
  albumSummary.innerHTML = `다시 풀 문제 <b>${notes.length}</b>개 · 기억 회복 <b>${save.recovered || 0}</b>번<br>틀렸던 미션을 다시 풀어 한 번에 맞히면 노트에서 지워져요. 다른 난이도로 풀어도 돼요.`;
  albumGrid.hidden = true; albumDetail.hidden = true; albumJournal.hidden = false;
  setAlbumTab("notes");
  albumJournal.innerHTML = notes.length === 0
    ? `<p class="gallery-empty">${save.recovered ? "오답 노트가 텅 비었어요! 모든 기억을 되찾았어요. ✨" : "아직 틀린 문제가 없어요. 문제를 틀리면 여기에 모여요."}</p>`
    : `<section class="journal-section">${notes.map(({ mission, note }) => {
      const chapter = chapterById.get(mission.chapter);
      const landmark = mission.landmark ? landmarkById.get(mission.landmark) : null;
      const v = mission.levels?.[note.level] || mission.levels?.[2] || mission.levels?.[1];
      return `<button class="journal-item note-item" type="button" data-review="${missions.indexOf(mission)}">
        <span class="journal-icon">${mission.icon || "📝"}</span>
        <span class="journal-text"><b>${escapeHtml(v?.question || mission.title)}</b><small>${escapeHtml(chapter?.name || "")} · ${escapeHtml(landmark?.name || mission.title)} · ${note.n}번 틀림</small></span>
        <span class="journal-play">다시 도전 ▶</span></button>`;
    }).join("")}</section>`;
}

// ---------------------------------------------------------------------------
// 칭호와 업적
// ---------------------------------------------------------------------------
const chapterDone = (id) => isStorySeen(`epilogue:${id}`);
const BADGES = [
  { id: "first-step", icon: "👣", title: "첫 발걸음", desc: "미션을 처음으로 풀기", test: () => completedByMode.map.size + completedByMode.field.size >= 1 },
  { id: "ten-missions", icon: "🧭", title: "부지런한 탐험가", desc: "미션 30개 풀기", test: () => new Set([...completedByMode.map, ...completedByMode.field]).size >= 30 },
  { id: "songdo", icon: "🐚", title: "갯벌 지킴이", desc: "송도의 기억을 모두 되찾기", test: () => chapterDone("songdo") },
  { id: "port", icon: "🚂", title: "첫 기차 승객", desc: "개항장의 기억을 모두 되찾기", test: () => chapterDone("port") },
  { id: "ganghwa", icon: "⛵", title: "바닷길 수호자", desc: "강화도의 기억을 모두 되찾기", test: () => chapterDone("ganghwa") },
  { id: "yeongjong", icon: "🗼", title: "등대지기 견습생", desc: "영종도의 기억을 모두 되찾기", test: () => chapterDone("yeongjong") },
  { id: "bupyeong", icon: "🏮", title: "담장 너머의 증인", desc: "부평의 기억을 모두 되찾기", test: () => chapterDone("bupyeong") },
  { id: "keeper", icon: "🔥", title: "인천 등불지기", desc: "모든 지역을 되찾고 마지막 이야기 보기", test: () => isStorySeen("finale") },
  { id: "cards-10", icon: "🃏", title: "카드 수집가", desc: "랜드마크 카드 10장 모으기", test: () => getOwnedCardCount() >= 10 },
  { id: "cards-all", icon: "📚", title: "도감 박사", desc: "랜드마크 카드 모두 모으기", test: () => getOwnedCardCount() >= landmarks.length },
  { id: "gold-1", icon: "✨", title: "반짝반짝", desc: "골드 카드 1장 얻기", test: () => getGoldCardCount() >= 1 },
  { id: "gold-5", icon: "👑", title: "골드 수집가", desc: "골드 카드 5장 얻기", test: () => getGoldCardCount() >= 5 },
  { id: "rainbow-1", icon: "🌈", title: "무지개 사냥꾼", desc: "레인보우 카드 1장 얻기", test: () => getRainbowCardCount() >= 1 },
  { id: "perfect-20", icon: "🎯", title: "한 번에 척척", desc: "미션 20개를 한 번에 맞히기", test: () => save.perfect.length >= 20 },
  { id: "hard-10", icon: "💪", title: "난이도 도전자", desc: "내 학년보다 한 단계 어려운 문제 10개를 한 번에 맞히기 (중·고등학생은 '심화')", test: () => (save.gold || []).length >= 10 },
  { id: "field-1", icon: "📍", title: "현장 탐험가", desc: "현장 탐험으로 랜드마크 1곳 직접 찾아가기", test: () => landmarks.some((l) => getCardState(l).visited) },
  { id: "games-10", icon: "🎮", title: "놀이 박사", desc: "미니게임 보너스 미션 10개 끝내기", test: () => missions.filter((m) => m.levels?.[1]?.type && (completedByMode.map.has(m.id) || completedByMode.field.has(m.id))).length >= 10 },
  { id: "review-5", icon: "📝", title: "오답 정복자", desc: "오답 노트에서 기억 5번 회복하기", test: () => (save.recovered || 0) >= 5 },
  { id: "stories-50", icon: "📖", title: "이야기꾼", desc: "이야기 50편 보기", test: () => new Set(save.storySeen.map((k) => k.replace(/^(map|field):/, ""))).size >= 50 },
  { id: "my-ember", icon: "💌", title: "여섯 번째 불씨", desc: "가족에게 들은 이야기를 불씨로 남기기", test: () => Boolean(save.myEmber) },
  { id: "observe-3", icon: "📸", title: "현장 관찰가", desc: "현장 관찰 미션 3곳에서 사진과 생각 남기기", test: () => (window.IncheonFieldNotes?.count() || 0) >= 3 },
  { id: "observe-10", icon: "🔭", title: "눈 밝은 탐험대원", desc: "현장 관찰 미션 10곳 끝내기", test: () => (window.IncheonFieldNotes?.count() || 0) >= 10 },
];

// 세트를 다 모으면 받는 칭호
CARD_SETS.forEach((set) => BADGES.push({ id: `set-${set.id}`, icon: set.icon, title: set.title, desc: `'${set.name}' 카드 세트 모두 모으기`, test: () => getSetProgress(set).done }));

function titleLabel() {
  const badge = BADGES.find((b) => b.id === save.title && (save.badges || []).includes(b.id));
  return badge ? `[${badge.title}] ` : "";
}

let badgeQueue = [];
function checkAchievements() {
  save.badges ||= [];
  const fresh = BADGES.filter((b) => !save.badges.includes(b.id) && (() => { try { return b.test(); } catch { return false; } })());
  if (fresh.length === 0) return;
  fresh.forEach((b) => save.badges.push(b.id));
  persist();
  if (fresh.length > 2) {
    // 한꺼번에 많이 얻으면(예: 예전에 많이 진행한 학생) 한 번만 알려 줍니다.
    badgeQueue.push({ icon: "🏅", title: `칭호 ${fresh.length}개`, desc: fresh.map((b) => b.title).slice(0, 3).join(", ") + (fresh.length > 3 ? " 외" : "") });
  } else badgeQueue.push(...fresh);
  flushBadges();
}
function flushBadges() {
  if (badgeQueue.length === 0) return;
  if (!storyBox.hidden || !quizModal.hidden) { window.setTimeout(flushBadges, 1500); return; }
  const badge = badgeQueue.shift();
  showToast(`${badge.icon} 새 칭호: ${badge.title}`, `${badge.desc} · 도감의 '칭호'에서 달 수 있어요`, { landmark: true, duration: 3200, sound: "stamp" });
  if (badgeQueue.length) window.setTimeout(flushBadges, 3500);
}

function renderBadges() {
  const owned = new Set(save.badges || []);
  albumKicker.textContent = "";
  albumTitle.textContent = "칭호와 업적";
  albumSummary.innerHTML = `얻은 칭호 <b>${owned.size}/${BADGES.length}</b>개${save.title && owned.has(save.title) ? ` · 지금 단 칭호: <b>${escapeHtml(BADGES.find((b) => b.id === save.title)?.title || "")}</b>` : ""}<br>얻은 칭호를 누르면 이름 앞에 달 수 있어요.`;
  albumGrid.hidden = true; albumDetail.hidden = true; albumJournal.hidden = false;
  setAlbumTab("badges");
  albumJournal.innerHTML = `<div class="badge-grid">${BADGES.map((b) => {
    const on = owned.has(b.id);
    const worn = on && save.title === b.id;
    return `<button type="button" class="badge-card ${on ? "on" : ""} ${worn ? "worn" : ""}" ${on ? `data-wear="${b.id}"` : "disabled"}>
      <span class="badge-icon">${on ? b.icon : "🔒"}</span>
      <b>${on ? b.title : "???"}</b>
      <small>${b.desc}</small>
      ${worn ? '<em>달고 있음</em>' : ""}
    </button>`;
  }).join("")}</div>`;
}

const isStorySeen = (key) => save.storySeen.includes(`map:${key}`) || save.storySeen.includes(`field:${key}`);

function buildJournal() {
  const sections = [{ id: "start", title: "여행의 시작", items: [{ key: "intro", title: "미추를 만나다", sub: "잿빛이 된 인천, 시간 등불지기와의 첫 만남", lines: story.intro }] }];
  chapters.forEach((chapter) => {
    const items = [];
    const chapterStory = story.chapters?.[chapter.id] || {};
    if (chapterStory.prologue) items.push({ key: `chapter:${chapter.id}`, title: `${chapter.name}에 도착하다`, sub: "새 지역의 첫 이야기", lines: chapterStory.prologue });
    const chapterMissions = getChapterMissions(chapter.id);
    const lastArea = [...chapterMissions].reverse().find((m) => !m.landmark && m.required);
    chapterMissions.forEach((mission) => {
      const encounter = story.encounters?.[mission.id];
      if (Array.isArray(encounter) && encounter.length) {
        const landmark = mission.landmark ? landmarkById.get(mission.landmark) : null;
        items.push({ key: `meet:${mission.id}`, title: `${landmark ? landmark.name : mission.title} · 그 시대 사람과의 만남`, sub: story.scenes?.[mission.id]?.when || mission.subtitle, lines: encounter });
      }
      if (story.after?.[mission.id]) items.push({ key: `after:${mission.id}`, title: `${mission.title} · 그 뒤의 이야기`, sub: mission.subtitle, lines: story.after[mission.id] });
      if (mission.landmark && mission.required) {
        const required = getLandmarkRequired(mission.landmark);
        if (required[required.length - 1] === mission && story.landmarks?.[mission.landmark]) {
          const landmark = landmarkById.get(mission.landmark);
          items.push({ key: `landmark:${landmark.id}`, title: `${landmark.name}의 색이 돌아오다`, sub: landmark.caption || "", lines: story.landmarks[landmark.id] });
        }
      }
      if (mission === lastArea && chapterStory.areaDone) items.push({ key: `area:${chapter.id}`, title: `${chapter.name}의 거리에 색이 번지다`, sub: "지역 미션을 모두 끝냈을 때", lines: chapterStory.areaDone });
    });
    if (chapterStory.epilogue) items.push({ key: `epilogue:${chapter.id}`, title: "불씨를 돌려받다", sub: "지역의 기억을 모두 되찾았을 때", lines: chapterStory.epilogue, ember: true });
    sections.push({ id: chapter.id, title: chapter.name, items });
  });
  // 인물 이야기: 본 적이 있거나, 그 지역 랜드마크를 그만큼 되살렸으면 열립니다.
  chapters.forEach((chapter) => {
    const eps = story.episodes?.[chapter.id];
    if (!eps?.length) return;
    const castId = (story.chapters?.[chapter.id]?.epilogue || []).find((l) => l[2])?.[2];
    const person = castId ? story.cast?.[castId] : null;
    const restored = getChapterLandmarks(chapter.id).filter((l) => isLandmarkRestored(l.id)).length;
    sections.push({ id: `cast-${chapter.id}`, title: `인물 이야기 · ${person?.name || chapter.name}`, castNote: `${chapter.name}의 랜드마크를 되살리면 열려요`,
      items: eps.map((ep, i) => ({ key: `episode:${chapter.id}:${i + 1}`, title: `${i + 1}화 · ${ep.title}`, sub: person ? `${person.name}의 기억 ${i + 1}` : "", lines: ep.lines, open: restored > i })) });
  });
  if (story.bridges?.length) sections.push({ id: "lineage", title: "등불의 계보", castNote: "두 지역의 기억을 모두 되찾으면 이어진 이야기가 열려요",
    items: story.bridges.map((b) => ({ key: `bridge:${b.id}`, title: b.title, sub: `${b.from} → ${b.to}`, lines: b.lines, open: isBridgeReady(b) })) });
  if (story.interludes) sections.push({ id: "fog", title: "안개의 목소리", items: Object.keys(story.interludes).sort().map((n) => ({ key: `interlude:${n}`, title: `불씨 ${n}개 · 안개가 속삭이다`, sub: "불씨를 모을 때마다 들려오는 목소리", lines: story.interludes[n] })) });
  if (story.finale) sections.push({ id: "end", title: "마지막 이야기", items: [
    { key: "finale", title: "안개가 걷히다", sub: "모든 지역을 되찾았을 때", lines: story.finale },
    ...(story.letter ? [{ key: "letter", title: "미추의 편지", sub: "새 등불지기에게", letter: true, open: isStorySeen("finale") }] : []),
  ] });
  return sections;
}

let journalItems = new Map();
function renderJournal() {
  const sections = buildJournal();
  journalItems = new Map(sections.flatMap((section) => section.items.map((item) => [item.key, item])));
  const all = [...journalItems.values()];
  const isOpen = (item) => item.open || isStorySeen(item.key);
  const seen = all.filter(isOpen).length;
  const embers = chapters.filter((chapter) => isStorySeen(`epilogue:${chapter.id}`));
  // 안개의 단서: 결말 대사 가운데 '안개'가 나오는 줄을 모읍니다.
  const clues = chapters.map((chapter) => {
    const line = (story.chapters?.[chapter.id]?.epilogue || []).find((l) => !l[2] && l[1].includes("안개"));
    return { chapter, line, open: isStorySeen(`epilogue:${chapter.id}`) };
  }).filter((clue) => clue.line);
  albumKicker.textContent = "";
  albumTitle.textContent = "미추의 기억 일지";
  albumSummary.innerHTML = `되찾은 이야기 <b>${seen}/${all.length}</b>편 · 불씨 <b>${embers.length}/${chapters.length}</b>개<br>한 번 본 이야기는 언제든 다시 볼 수 있어요. 잠긴 이야기는 탐험하면 열려요.`;
  albumGrid.hidden = true;
  albumDetail.hidden = true;
  albumJournal.hidden = false;
  setAlbumTab("journal");
  const embersHtml = chapters.map((chapter) => {
    const open = isStorySeen(`epilogue:${chapter.id}`);
    const castId = (story.chapters?.[chapter.id]?.epilogue || []).find((l) => l[2])?.[2];
    const person = castId ? story.cast?.[castId] : null;
    return `<div class="ember ${open ? "on" : ""}" title="${chapter.name}">
      <span class="ember-dot">${open ? (person?.icon || "🔥") : "·"}</span>
      <small>${chapter.name}</small><b>${open && person ? escapeHtml(person.name) : "???"}</b></div>`;
  }).join("") + `<button type="button" class="ember mine ${save.myEmber ? "on" : ""}" title="여섯 번째 불씨" data-my-ember>
      <span class="ember-dot">${save.myEmber ? "🔥" : "?"}</span><small>여섯 번째</small><b>${save.myEmber ? "나의 이야기" : "가족 인터뷰"}</b></button>`;
  albumJournal.innerHTML = `
    <div class="journal-banner ${embers.length === chapters.length ? "complete" : ""}">
      <img src="./assets/story/embers-ring.jpg" alt="" />
      <p>${embers.length === chapters.length ? "다섯 불씨가 모두 모였어요! 미추의 등불이 가장 밝게 빛나요." : `불씨 다섯 개를 모으면 안개의 비밀이 밝혀져요. (지금 ${embers.length}개)`}</p>
    </div>
    <div class="journal-embers">${embersHtml}</div>
    ${save.myEmber ? "" : `<button type="button" class="my-ember-cta" data-my-ember>💬 여섯 번째 불씨는 <b>가족 인터뷰</b>로 얻어요. 가족에게 옛 인천 이야기를 여쭤보고 적어 보세요 →</button>`}
    ${clues.length ? `<div class="journal-clues"><h4>🔍 안개의 단서 ${clues.filter((c) => c.open).length}/${clues.length}</h4>
      ${clues.map((c) => `<p class="${c.open ? "on" : ""}"><b>${c.chapter.name}</b> ${c.open ? escapeHtml(fillStory(c.line[1])) : "아직 찾지 못한 단서예요."}</p>`).join("")}</div>` : ""}
    ${sections.map((section) => {
      const open = section.items.filter(isOpen).length;
      return `<section class="journal-section">
        <h4>${escapeHtml(section.title)} <small>${open}/${section.items.length}</small></h4>
        ${section.items.map((item) => {
          const unlocked = isOpen(item);
          if (item.letter) return `<button class="journal-item ${unlocked ? "letter-item" : "locked"}" type="button" ${unlocked ? "data-letter" : "disabled"}>
            <span class="journal-icon">${unlocked ? "💌" : "🔒"}</span>
            <span class="journal-text"><b>${unlocked ? item.title : "아직 열리지 않은 기억"}</b><small>${unlocked ? item.sub : ""}</small></span>
            <span class="journal-play">${unlocked ? "읽기 ▶" : ""}</span></button>`;
          return `<button class="journal-item ${unlocked ? "" : "locked"} ${item.ember ? "ember-item" : ""} ${item.key.startsWith("after:") ? "after-item" : ""}" type="button" ${unlocked ? `data-journal="${escapeHtml(item.key)}"` : "disabled"}>
            <span class="journal-icon">${unlocked ? (item.ember ? "🔥" : item.key.startsWith("meet:") ? "🕰" : item.key.startsWith("after:") ? "💬" : item.key.startsWith("interlude:") ? "🌫️" : item.key.startsWith("episode:") ? "🎞️" : item.key.startsWith("landmark:") ? "✦" : "📖") : "🔒"}</span>
            <span class="journal-text"><b>${unlocked ? escapeHtml(item.title) : "아직 열리지 않은 기억"}</b><small>${unlocked ? escapeHtml(item.sub || "") : escapeHtml(section.castNote || (section.id === "start" || section.id === "end" ? "" : section.id === "fog" ? "불씨를 모으면 열려요" : `${section.title}을(를) 탐험하면 열려요`))}</small></span>
            <span class="journal-play">${unlocked ? "다시 보기 ▶" : ""}</span>
          </button>`;
        }).join("")}
      </section>`;
    }).join("")}`;
}

// ── 미추의 편지와 여섯 번째 불씨 ──────────────────────────────────────────
function openLetter(onDone) {
  albumModal.hidden = false;
  albumAfterClose = onDone || null;
  renderLetter();
}

function renderLetter({ edit = false } = {}) {
  const letter = story.letter;
  if (!letter) return;
  albumKicker.textContent = "";
  albumTitle.textContent = "미추의 편지";
  albumSummary.innerHTML = "모든 지역을 되찾은 등불지기에게 미추가 남긴 편지예요.";
  albumGrid.hidden = true;
  albumDetail.hidden = true;
  albumJournal.hidden = false;
  setAlbumTab("journal");
  albumJournal.innerHTML = `
    <article class="letter-paper">
      <p class="letter-greeting">${escapeHtml(fillStory(letter.greeting))}</p>
      ${letter.body.map((para) => `<p>${escapeHtml(fillStory(para))}</p>`).join("")}
      <p class="letter-sign">${escapeHtml(fillStory(letter.sign))}</p>
    </article>
    ${renderMyEmberSection({ edit, where: "letter" })}
    <div class="detail-actions"><button type="button" data-album-back-journal>기억 일지로</button><button type="button" class="primary" data-album-close>닫기</button></div>`;
}

// 여섯 번째 불씨: 가족 인터뷰. 기억 일지에서 언제든 쓸 수 있고, 편지 아래에서도 보여요.
const EMBER_QUESTIONS = [
  "어렸을 때 살던 동네는 어떤 모습이었어요?",
  "그때 인천(우리 동네)에서 가장 자주 가던 곳은 어디예요?",
  "지금은 사라졌지만 그리운 것이 있어요?",
  "그때 아이들은 무엇을 하며 놀았어요?",
  "처음 보고 깜짝 놀랐던 새로운 것이 있었어요?",
];
function renderMyEmberSection({ edit = false, where = "page" } = {}) {
  const mine = save.myEmber;
  if (mine && !edit) {
    return `<section class="my-ember">
      <h4>🔥 여섯 번째 불씨 · 나의 이야기</h4>
      <div class="my-ember-card">
        <span class="ember-dot big">🔥</span>
        ${mine.when || mine.where ? `<p class="my-ember-meta">${escapeHtml([mine.when, mine.where].filter(Boolean).join(" · "))}</p>` : ""}
        <blockquote>${escapeHtml(mine.text)}</blockquote>
        <small>${mine.from ? `${escapeHtml(mine.from)}에게 들은 이야기 · ` : ""}${new Date(mine.at).toLocaleDateString("ko-KR")}</small>
        <div class="my-ember-actions">
          <button type="button" class="journal-mini primary" data-ember-card>🖼️ 불씨 카드 저장하기</button>
          <button type="button" class="journal-mini" data-ember-edit="${where}">고쳐 쓰기</button>
        </div>
        <small class="my-ember-help">카드 그림을 저장해 학급 게시판에 붙이거나 가족에게 보여 주세요.</small>
      </div>
    </section>`;
  }
  return `<section class="my-ember">
    <h4>🔥 여섯 번째 불씨 · 가족 인터뷰</h4>
    <p class="my-ember-help">미추의 등불은 사람에게서 사람에게로 건네졌어요. 이번엔 여러분 차례예요! 가족이나 이웃 어른께 옛날 인천(또는 우리 동네) 이야기를 여쭤보고, 들은 이야기를 불씨로 남겨요. 이 글은 이 기기에만 저장돼요.</p>
    <details class="my-ember-qs"><summary>💬 이렇게 여쭤봐요 (질문 예시)</summary><ul>${EMBER_QUESTIONS.map((q) => `<li>${escapeHtml(q)}</li>`).join("")}</ul></details>
    <form class="my-ember-form" data-ember-form data-where="${where}">
      <div class="my-ember-row">
        <label>누구에게 들었나요? <input name="from" maxlength="12" placeholder="예: 할머니" value="${escapeHtml(mine?.from || "")}" /></label>
        <label>언제 이야기예요? <input name="when" maxlength="20" placeholder="예: 1980년대" value="${escapeHtml(mine?.when || "")}" /></label>
      </div>
      <label>어디 이야기예요? <input name="where" maxlength="20" placeholder="예: 송도 바닷가, 우리 동네 시장" value="${escapeHtml(mine?.where || "")}" /></label>
      <label>들은 이야기 <textarea name="text" maxlength="200" rows="4" required placeholder="예: 할머니가 어릴 때는 동네 앞까지 바닷물이 들어와서 조개를 주웠대요.">${escapeHtml(mine?.text || "")}</textarea></label>
      <p class="gallery-error" aria-live="polite"></p>
      <button type="submit" class="journal-mini primary">🔥 불씨로 남기기</button>
    </form>
  </section>`;
}
function renderMyEmberPage({ edit = false } = {}) {
  albumKicker.textContent = "";
  albumTitle.textContent = "여섯 번째 불씨";
  albumSummary.innerHTML = "다섯 개의 불씨는 옛사람들이 남겼어요. 여섯 번째 불씨는 <b>여러분이 가족에게 들은 이야기</b>예요.";
  albumGrid.hidden = true;
  albumDetail.hidden = true;
  albumJournal.hidden = false;
  setAlbumTab("journal");
  albumJournal.innerHTML = `${renderMyEmberSection({ edit, where: "page" })}
    <div class="detail-actions"><button type="button" data-album-back-journal>기억 일지로</button><button type="button" class="primary" data-album-close>닫기</button></div>`;
}
// 미추가 학생의 이야기를 듣고 하는 말
function emberReactionLines(mine) {
  const who = mine.from || "어른";
  const place = mine.where ? `${mine.where}의 ` : "";
  return [
    ["surprised", `우와, ${who}에게 이런 이야기를 들었구나!`],
    ["normal", `“${mine.text}”`],
    ["happy", `${place}이 기억은 아무 책에도 안 나오는, ${who}만 아는 이야기야. 그래서 더 소중해.`],
    ["surprised", "봐, 등불 속에 새 불씨가 하나 켜졌어! 여섯 번째 불씨야."],
    ["happy", "{name}, 네가 물어봐 줬기 때문에 이 이야기는 안개에 덮이지 않을 거야. 이번엔 네가 친구들에게 들려줄 차례야!"],
  ];
}
// 불씨 카드 그림(1080×1350) 만들기
function wrapLines(ctx, text, maxWidth) {
  const out = []; let line = "";
  for (const ch of [...text]) {
    if (ch === "\n") { out.push(line); line = ""; continue; }
    const test = line + ch;
    if (ctx.measureText(test).width > maxWidth && line) { out.push(line); line = ch.trim() ? ch : ""; } else line = test;
  }
  if (line) out.push(line);
  return out;
}
async function downloadEmberCard() {
  const mine = save.myEmber; if (!mine) return;
  await document.fonts?.ready;
  const W = 1080, H = 1350, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d");
  const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#1b2f27"); g.addColorStop(1, "#0b1512"); x.fillStyle = g; x.fillRect(0, 0, W, H);
  const glow = x.createRadialGradient(W / 2, 330, 10, W / 2, 330, 330); glow.addColorStop(0, "rgba(255,196,92,.85)"); glow.addColorStop(.45, "rgba(255,140,60,.25)"); glow.addColorStop(1, "rgba(255,140,60,0)");
  x.fillStyle = glow; x.fillRect(0, 0, W, 700);
  x.strokeStyle = "rgba(242,201,76,.7)"; x.lineWidth = 6; x.strokeRect(40, 40, W - 80, H - 80);
  const font = (w, size) => `${w} ${size}px Pretendard, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif`;
  x.textAlign = "center"; x.fillStyle = "#c8f560"; x.font = font(800, 34); x.fillText("INCHEON GO!  ·  여섯 번째 불씨", W / 2, 120);
  x.font = font(400, 150); x.fillText("🔥", W / 2, 400);
  x.fillStyle = "#fff4d6"; x.font = font(800, 56); x.fillText(`${getCurrentProfile().name || "탐험대원"}의 불씨`, W / 2, 520);
  const meta = [mine.when, mine.where].filter(Boolean).join("  ·  ");
  if (meta) { x.fillStyle = "#f2c94c"; x.font = font(700, 36); x.fillText(meta, W / 2, 585); }
  x.fillStyle = "#eef6ef"; x.font = font(500, 44);
  const lines = wrapLines(x, `“${mine.text}”`, W - 220).slice(0, 9);
  const top = Math.max(660, 880 - (lines.length - 1) * 33);
  lines.forEach((l, i) => x.fillText(l, W / 2, top + i * 66));
  x.fillStyle = "#9fb3a8"; x.font = font(600, 34);
  x.fillText(`${mine.from ? `${mine.from}에게 들은 이야기` : "가족에게 들은 이야기"}  ·  ${new Date(mine.at).toLocaleDateString("ko-KR")}`, W / 2, H - 170);
  x.fillStyle = "#c8f560"; x.font = font(700, 30); x.fillText("잊지 않고, 묻고, 들려주는 것. 그게 색을 지키는 방법이야. — 미추", W / 2, H - 110);
  c.toBlob((blob) => {
    if (!blob) return;
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "my-ember-card.png";
    document.body.append(a); a.click(); a.remove(); window.setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }, "image/png");
}

function replayJournal(key) {
  const item = journalItems.get(key);
  if (!item) return;
  albumModal.hidden = true;
  const replayLines = () => playStory(key, item.lines, () => {
    albumModal.hidden = false;
    renderJournal();
  }, { replay: true });
  if (key.startsWith("epilogue:")) playRestoreCinematic(key.slice("epilogue:".length), replayLines);
  else if (key === "intro") playOpeningCinematic(replayLines);
  else if (key === "finale") playFinaleCinematic(replayLines);
  else if (key.startsWith("meet:")) playTimePortal(key.slice("meet:".length), replayLines, { replay: true });
  else if (key.startsWith("chapter:")) playCinematic("playRegionFlyover", key.slice("chapter:".length), replayLines);
  else if (key.startsWith("bridge:")) playCinematic("playLanternRelay", (story.bridges || []).find((b) => `bridge:${b.id}` === key), replayLines);
  else replayLines();
}

// 색 복원 장면(three.js). 모듈이 없거나 실패하면 바로 다음으로 넘어갑니다.
function playRestoreCinematic(chapterId, next) {
  const cinematic = window.IncheonRestoreCinematic;
  if (!cinematic) { next(); return; }
  cinematic.play(chapterId).catch(() => {}).then(() => next());
}

// 여는 장면(three.js): 안개에 색을 잃은 인천과 미추의 등불.
// 이번 화면에서 오프닝을 직접 봤으면 시작할 때 곧바로 미추의 대사로 이어요.
let openingPreviewed = false;
function playOpeningCinematic(next) {
  const cinematic = window.IncheonRestoreCinematic;
  if (!cinematic?.playOpening) { next(); return; }
  cinematic.playOpening().catch(() => {}).then(() => next());
}

// three.js 장면 하나를 틀고, 끝나면(또는 못 틀면) next 로 넘어갑니다.
function playCinematic(method, arg, next) {
  const play = window.IncheonRestoreCinematic?.[method];
  if (!play || !arg) { next(); return; }
  play(arg).catch(() => {}).then(() => next());
}

// 마지막 장면(three.js): 다섯 불씨가 모여 인천 전체에 색이 번집니다.
function playFinaleCinematic(next) {
  const cinematic = window.IncheonRestoreCinematic;
  if (!cinematic?.playFinale) { next(); return; }
  cinematic.playFinale().catch(() => {}).then(() => next());
}

// 시간의 문(three.js): 옛날 사람을 만나러 갈 때만. '오늘' 장면이면 바로 넘어갑니다.
// 터널에는 그 사이 시대의 '기억 사진'이 스쳐 가요: 역사 사건 장면 + 이미 만나 본 장면.
let lastPortal = null;   // 바로 앞에 지난 시간의 문: { year, chapter }
function playTimePortal(missionId, next, { replay = false } = {}) {
  const cinematic = window.IncheonRestoreCinematic;
  const scene = story.scenes?.[missionId];
  const when = scene?.when || "";
  if (!cinematic?.playTimePortal || !when || /^오늘/.test(when)) { next(); return; }
  // 바로 앞에 지난 시간의 문과 20년 안쪽 시대면 다시 지나지 않아요(미션마다 같은 영상이 되풀이되지 않게)
  // (같은 지역에서 바로 앞 문과 20년 안쪽 시대일 때만 · 일지 다시 보기는 언제나 보여 줘요)
  const year = Number(String(when).match(/(\d{3,4})년/)?.[1]) || null, chapter = missionById.get(missionId)?.chapter;
  if (!replay && year && lastPortal?.year && lastPortal.chapter === chapter && Math.abs(year - lastPortal.year) <= 20) { next(); return; }
  if (!replay) lastPortal = { year, chapter };
  cinematic.playTimePortal({ when, image: scene.image || "", memories: getTimeMemories(missionId, when) }).catch(() => {}).then(() => next());
}

function getTimeMemories(missionId, when) {
  const yearOf = (text) => Number(String(text || "").match(/(\d{3,4})년/)?.[1]) || null;
  const target = yearOf(when);
  const now = new Date().getFullYear();
  const byYear = new Map();
  Object.entries(story.scenes || {}).forEach(([key, item]) => {
    const year = yearOf(item?.when);
    if (!year || !item.image || key === missionId) return;
    if (target && !(year > target && year < now)) return;
    const known = key.startsWith("ev-") || save.storySeen.includes(`${gameMode}:meet:${key}`);
    if (known && !byYear.has(year)) byYear.set(year, { year, image: item.image });
  });
  // 오늘에 가까운 것부터, 고르게 최대 5장
  const list = [...byYear.values()].sort((a, b) => b.year - a.year);
  if (list.length <= 5) return list;
  return Array.from({ length: 5 }, (_, i) => list[Math.round((i * (list.length - 1)) / 4)]);
}

function openAlbum() {
  sfx("open");
  albumModal.classList.remove("earned-mode");
  albumSetFilter = "";
  renderAlbumGrid();
  albumModal.hidden = false;
}

let albumAfterClose = null;
function closeAlbum() {
  albumModal.hidden = true;
  albumModal.classList.remove("earned-mode");
  const after = albumAfterClose;
  albumAfterClose = null;
  after?.();
}

function showCardDetail(id, { earned = false, gold = false, rainbow = false } = {}) {
  const landmark = landmarkById.get(id);
  if (!landmark) return;
  const state = getCardState(landmark);
  const chapter = chapterById.get(landmark.chapter);
  albumGrid.hidden = true;
  albumJournal.hidden = true;
  setAlbumTab("cards");
  albumDetail.hidden = false;
  if (!state.owned) {
    const set = setByLandmark.get(landmark.id);
    const required = getLandmarkRequired(landmark.id);
    const done = countComplete(required);
    const next = getCardNextStep(landmark.id);
    // 다음 미션이 다른 곳이면 어디인지 알려 줍니다. 그곳도 아직 못 얻은 카드면 이름 대신 지역만 말해요.
    const nextLandmark = next?.landmark && next.landmark !== landmark.id ? landmarkById.get(next.landmark) : null;
    const nextPlace = next && next.landmark !== landmark.id
      ? (nextLandmark && getCardState(nextLandmark).owned ? nextLandmark.name : chapterById.get(next.chapter)?.name)
      : "";
    albumDetail.innerHTML = `
      ${renderCardHtml(landmark, { big: true })}
      <div>
        <h3>아직 찾지 못한 카드</h3>
        <p class="detail-caption">${set ? `${set.icon} ${escapeHtml(set.name)} 세트 · ` : ""}${chapter.name} 지역</p>
        <ul>
          ${landmark.caption ? `<li>🔎 단서: ${escapeHtml(landmark.caption)}</li>` : ""}
          <li>📋 필수 미션 <b>${done}/${required.length}</b>개 해결</li>
          ${next ? `<li>👉 ${next.landmark === landmark.id ? `다음 할 일: 「${escapeHtml(next.title)}」 미션 풀기` : `먼저 「${escapeHtml(next.title)}」 미션을 풀어야 길이 열려요${nextPlace ? ` (${escapeHtml(nextPlace)})` : ""}`}</li>` : ""}
          ${gameMode === "field" ? "<li>📍 현장 탐험에서는 그곳 가까이 가야 미션이 열려요</li>" : ""}
        </ul>
        <div class="field-note-slot" data-field-note="${landmark.id}"></div>
        <div class="detail-actions">
          ${next ? `<button class="primary" data-album-mission="${missions.indexOf(next)}" type="button">미션 풀러 가기 →</button>` : ""}
          <button class="${next ? "" : "primary"}" data-album-chapter="${chapter.id}" type="button">${chapter.name} 탐험하러 가기 →</button>
          <button data-album-back type="button">도감으로</button>
        </div>
      </div>`;
    window.dispatchEvent(new CustomEvent("incheon-go:card-detail", { detail: { id, owned: false } }));
    return;
  }
  const badge = (on, label) => `<span class="${on ? "on" : ""}">${on ? "★" : "☆"} ${label}</span>`;
  const challenge = LEVELS[getChallengeLevel()].name;
  albumDetail.innerHTML = `
    <div class="flip-wrap">
      <div class="flip-card" data-flip role="button" tabindex="0" aria-label="카드 뒤집기">
        <div class="flip-inner">
          <div class="flip-face front">${renderCardHtml(landmark, { big: true, earned })}</div>
          <div class="flip-face back">${renderCardBackHtml(landmark, state)}</div>
        </div>
      </div>
      <p class="flip-hint">↻ 카드를 눌러 뒷면을 보세요</p>
    </div>
    <div>
      ${earned ? (rainbow ? '<p class="earned-title rainbow-text">🌈 가장 귀한 레인보우 카드예요!</p>' : gold ? '<p class="earned-title gold-text">✦ 골드 카드로 빛나요!</p>' : '<p class="earned-title">새 카드를 얻었어요!</p>') : ""}
      <h3>${landmark.name}</h3>
      <p class="detail-caption">${landmark.caption || ""}</p>
      <ul>${(landmark.facts || []).map((fact) => `<li>${fact}</li>`).join("")}</ul>
      <div class="badge-list">
        ${badge(true, "랜드마크 해방")}
        ${badge(state.perfect, state.perfect ? "필수 미션을 모두 한 번에 정답" : "필수 미션을 모두 한 번에 맞히면 별 하나 더 (다시 풀어도 돼요)")}
        ${badge(state.visited || state.master, state.visited ? "현장 탐험으로 직접 방문" : state.master ? `'${challenge}' 난이도로 모두 한 번에 정답` : `현장에 직접 가거나, 미션 창의 문제 난이도를 '${challenge} 고정'으로 바꾸고 다시 풀어 모두 한 번에 맞히면 별 하나 더`)}
        <span class="gold-badge ${state.gold ? "on" : ""}">${state.gold ? "✦ 골드 카드!" : "✦ 골드 카드: 별 3개를 모두 모으면 돼요"}</span>
        <span class="gold-badge rainbow-badge ${state.rainbow ? "on" : ""}">${state.rainbow ? "🌈 레인보우 카드!" : `🌈 레인보우 카드: 현장에도 가고, '${challenge}' 난이도로도 모두 한 번에 맞히면 돼요`}</span>
      </div>
      ${earned ? "" : `<div class="field-note-slot" data-field-note="${landmark.id}"></div>`}
      <div class="detail-actions">
        ${earned
          ? '<button class="primary" data-album-close type="button">도감에 넣기 ✓</button>'
          : `<button class="primary" data-album-visit="${landmark.id}" type="button">지도에서 보기 →</button><button data-album-back type="button">도감으로</button>`}
      </div>
    </div>`;
  window.dispatchEvent(new CustomEvent("incheon-go:card-detail", { detail: { id, owned: true } }));
}

// 새 카드를 얻는 순간. 닫으면 onDone 을 부릅니다.
// 3D 카드 연출(card-3d.js)에 넘길 앞면 정보
function cardFaceData(landmark) {
  const state = getCardState(landmark);
  const [c1, c2] = cards.themes?.[landmark.chapter] || ["#1f8a8a", "#0d3b4a"];
  return {
    number: String(landmarks.indexOf(landmark) + 1).padStart(2, "0"),
    chapter: chapterById.get(landmark.chapter)?.name || "",
    name: landmark.name,
    caption: landmark.caption || landmark.englishName || "",
    art: cards.imageUrl(landmark.id),
    c1, c2,
    stars: Math.max(1, state.stars),
    gold: state.gold, rainbow: state.rainbow,
    setIcon: setByLandmark.get(landmark.id)?.icon || "",
  };
}

function showCardEarned(id, onDone, { gold = false, rainbow = false, revealed = false } = {}) {
  // 먼저 카드가 날아와 뒤집히는 3D 연출을 보여 주고, 끝나면 원래 카드 창을 엽니다.
  if (!revealed && window.IncheonCard3D && landmarkById.has(id)) {
    sfx(gold || rainbow ? "gold" : "card");
    Promise.resolve(window.IncheonCard3D.play(cardFaceData(landmarkById.get(id)), { gold, rainbow }))
      .finally(() => showCardEarned(id, onDone, { gold, rainbow, revealed: true }));
    return;
  }
  if (!revealed) sfx(gold || rainbow ? "gold" : "card");
  albumKicker.textContent = "";
  albumTitle.textContent = rainbow ? "🌈 레인보우 카드 획득! 🌈" : gold ? "✦ 골드 카드 획득! ✦" : "새 카드 획득!";
  albumModal.classList.toggle("rainbow-reveal", rainbow);
  if (rainbow) window.setTimeout(() => albumModal.classList.remove("rainbow-reveal"), 9000);
  const set = setByLandmark.get(id);
  const sp = set && getSetProgress(set);
  albumSummary.innerHTML = `지금까지 모은 카드 <b>${getOwnedCardCount()}/${landmarks.length}</b>장 · 골드 카드 <b>${getGoldCardCount()}</b>장 · 레인보우 카드 <b>${getRainbowCardCount()}</b>장`
    + (set ? `<br><span class="set-line">${set.icon} '${escapeHtml(set.name)}' 세트 <b>${sp.have}/${sp.total}</b>${sp.done ? " · 세트 완성!" : ` · ${sp.total - sp.have}장 더 모으면 칭호 [${escapeHtml(set.title)}]`}</span>` : "");
  showCardDetail(id, { earned: true, gold: gold || rainbow, rainbow });
  albumModal.classList.add("earned-mode");   // 얻은 순간에는 카드만: 탭·별 규칙은 숨기고 '도감에 넣기'를 아래에 붙여 둬요
  albumAfterClose = onDone || null;
  albumModal.hidden = false;
  renderAlbumButton({ bump: true });
}

// 카드 세트를 다 모은 순간: 세트 카드를 펼쳐 보여 주고, 닫으면 미추의 세트 이야기를 들려준 뒤 onDone 을 부릅니다.
function showSetComplete(set, onDone, revealed = false) {
  // 세트 카드가 차례로 날아와 부채꼴로 펼쳐지는 3D 연출을 먼저 보여 줍니다.
  if (!revealed && window.IncheonCard3D) {
    sfx("gold");
    Promise.resolve(window.IncheonCard3D.playSet(set.landmarks.map((lid) => landmarkById.get(lid)).filter(Boolean).map(cardFaceData)))
      .finally(() => showSetComplete(set, onDone, true));
    return;
  }
  if (!revealed) sfx("gold");
  albumModal.classList.remove("rainbow-reveal");
  albumKicker.textContent = "";
  albumTitle.textContent = `${set.icon} 세트 완성! ${set.icon}`;
  albumSummary.innerHTML = `'<b>${escapeHtml(set.name)}</b>' 카드 <b>${set.landmarks.length}</b>장을 모두 모았어요!`;
  albumGrid.hidden = true;
  albumJournal.hidden = true;
  setAlbumTab("cards");
  albumDetail.hidden = false;
  albumDetail.innerHTML = `<div class="set-complete">
      <div class="set-cards">${set.landmarks.map((id, i) => renderCardHtml(landmarkById.get(id)).replace("<button ", `<button style="animation-delay:${i * 0.12}s" tabindex="-1" `)).join("")}</div>
      <p class="earned-title">🏅 새 칭호 [${escapeHtml(set.title)}] · 도감의 '칭호'에서 이름 앞에 달 수 있어요</p>
      <div class="detail-actions"><button class="primary" data-album-close type="button">좋아요 ✓</button></div>
    </div>`;
  albumAfterClose = () => playStory(`set:${set.id}`, set.story, onDone);
  albumModal.hidden = false;
  renderAlbumButton({ bump: true });
}

// 여러 연출을 차례로 실행합니다. 각 단계는 끝나면 next() 를 부릅니다.
// 정답 뒤 연출(이야기·카드 획득 등)이 이어지는 동안: 미션 단추·표지를 잠깐 막아 둬요
let sequenceBusy = false, sequenceBusyTimer = 0;
function setSequenceBusy(on) {
  sequenceBusy = on; document.body.classList.toggle("seq-busy", on);
  window.clearTimeout(sequenceBusyTimer);
  if (on) sequenceBusyTimer = window.setTimeout(() => setSequenceBusy(false), 90000);   // 무엇이 끊겨도 1분 반 뒤엔 풀려요
}
function runSequence(steps, onDone) {
  const [first, ...rest] = steps;
  if (!first) {
    onDone?.();
    return;
  }
  first(() => runSequence(rest, onDone));
}

// ---------------------------------------------------------------------------
// 이야기: 안내 캐릭터의 대화 상자. 한 번 본 장면은 다시 나오지 않습니다(모드별로 기억).
// ---------------------------------------------------------------------------
let storyState = null;

// 이야기 그림: 대화 상자 위(story.art[장면 키])와 퀴즈 장면 위(scenes[미션].image)에 보여 줍니다.
const storyArt = document.createElement("img");
storyArt.className = "story-art";
storyArt.alt = "";
storyArt.hidden = true;
storyArt.style.cssText = "width:min(720px,100%);max-height:44vh;object-fit:cover;margin-bottom:10px;border-radius:18px;border:2px solid rgba(199,255,88,.45);box-shadow:0 18px 50px rgba(0,0,0,.55);animation:storyIn .4s ease-out";
storyBox.style.flexDirection = "column";
storyBox.style.alignItems = "center";
storyBox.style.justifyContent = "flex-end";
storyBox.prepend(storyArt);
storyArt.addEventListener("error", () => { storyArt.hidden = true; });
// 컷신 영상: story.videos[장면 키] 가 있으면 그림 대신 짧은 영상을 한 번 재생합니다(소리 없음, 마지막 장면에서 멈춤).
const storyVideo = document.createElement("video");
storyVideo.hidden = true;
storyVideo.muted = true;
storyVideo.playsInline = true;
storyVideo.setAttribute("playsinline", "");
storyVideo.preload = "auto";
storyVideo.style.cssText = storyArt.style.cssText + ";background:#0b1512;aspect-ratio:3/2";
storyBox.prepend(storyVideo);
storyVideo.addEventListener("error", () => { storyVideo.hidden = true; if (storyVideo.poster) showArt(storyArt, storyVideo.poster); });
function showStoryVideo(src, poster) {
  storyVideo.pause();
  if (!src || window.matchMedia?.("(prefers-reduced-motion: reduce)").matches) { storyVideo.hidden = true; return false; }
  storyVideo.poster = poster || "";
  if (storyVideo.getAttribute("src") !== src) storyVideo.src = src;
  storyVideo.currentTime = 0;
  storyVideo.hidden = false;
  storyVideo.play().catch(() => {});
  return true;
}

const quizArt = document.createElement("img");
quizArt.alt = "";
quizArt.hidden = true;
quizArt.className = "quiz-art";
quizArt.style.cssText = "display:block;width:100%;max-height:210px;object-fit:cover;margin:10px 0 2px;border-radius:14px;border:1px solid rgba(199,255,88,.35)";
quizEra.before(quizArt);
quizArt.addEventListener("error", () => { quizArt.hidden = true; });
// 퀴즈 장면 영상: story.scenes[미션].video 가 있으면 장면 그림 자리에 짧은 영상을 한 번 재생합니다.
const quizVideo = document.createElement("video");
quizVideo.hidden = true; quizVideo.muted = true; quizVideo.playsInline = true; quizVideo.setAttribute("playsinline", ""); quizVideo.preload = "auto";
quizVideo.style.cssText = quizArt.style.cssText + ";background:#0b1512"; quizVideo.className = "quiz-art";
quizArt.before(quizVideo);
quizVideo.addEventListener("error", () => { quizVideo.hidden = true; if (quizVideo.poster) showArt(quizArt, quizVideo.poster); });

// 퀴즈 창을 다른 용도(지역 복원·되찾은 랜드마크)로 쓸 때: 직전 문제의 그림·영상·낱말 풀이를 치워요
function clearQuizMedia() { quizVideo.pause(); quizVideo.hidden = true; quizArt.hidden = true; quizWords.hidden = true; quizWords.innerHTML = ""; }
function showArt(element, src) {
  element.hidden = !src;
  element.onerror = () => { element.hidden = true; };   // 그림 파일이 없으면 깨진 그림 대신 그냥 숨겨요
  if (src && element.getAttribute("src") !== src) element.src = src;
  else if (src && element.complete && !element.naturalWidth) element.hidden = true;   // 같은 그림이 이미 실패했으면 다시 숨겨요
}

// 대사 속 빈칸 채우기: {name} = 탐험대원 이름, {embers} = 지금까지 모은 불씨(끝낸 지역) 수
function fillStory(text) {
  const name = getCurrentProfile()?.name || "탐험대원";
  const embers = save.storySeen.filter((key) => key.startsWith(`${gameMode}:epilogue:`)).length;
  // "{name}아" 같은 부름말은 이름 끝 글자 받침에 맞춰 아/야로 바꿔 줘요(받침 없으면 "야", 한글이 아니면 생략).
  const last = name.charCodeAt(name.length - 1);
  const isHangul = last >= 0xac00 && last <= 0xd7a3;
  const call = isHangul ? ((last - 0xac00) % 28 ? "아" : "야") : "";
  return String(text ?? "").replaceAll("{name}아", name + call).replaceAll("{name}", name).replaceAll("{embers}", String(embers));
}

function stopStoryTyping({ finish = false } = {}) {
  if (!storyState?.typing) return;
  clearInterval(storyState.typing);
  storyState.typing = null;
  if (finish) storyText.textContent = storyState.fullText;
}

// 대사 한 줄 = [표정, 내용] 또는 [표정, 내용, 등장인물 id]. 등장인물은 story.cast 에 있습니다.
// 한 번만 나오는 그 시대 사람은 "@이름|때와 곳|아이콘" 으로 적습니다. 예) "@군사|1871년 · 광성보|⚔️"
function parseExtra(who) {
  if (typeof who !== "string" || !who.startsWith("@")) return null;
  const [name, role, icon] = who.slice(1).split("|");
  return { name, role: role || "", icon: icon || "👤", image: story.faces?.[who.slice(1)] || "", moods: story.faceMoods?.[who.slice(1)] };
}

function renderStoryLine() {
  const [mood, rawText, who] = storyState.lines[storyState.index];
  // 표정이 바뀌면 짧은 소리로 분위기를 알려 줍니다(기쁨·놀람·걱정).
  if (mood !== storyState.lastMood && mood !== "normal") window.IncheonSound?.sting(mood);
  storyState.lastMood = mood;
  const cast = who ? story.cast?.[who] || parseExtra(who) : null;
  if (cast) {
    // 표정 그림(cast.moods / story.faceMoods)이 있으면 대사의 표정에 맞춰 바꿉니다.
    const castImage = cast.moods?.[mood] || cast.image;
    storyPortrait.innerHTML = castImage
      ? `<img src="${castImage}" alt="${escapeHtml(cast.name || "")}" style="width:100%;height:auto;aspect-ratio:1;margin-top:auto;object-fit:cover;border-radius:50%;border:3px solid #16302a;background:#fdf3e1" />`
      : `<div style="width:100%;height:100%;display:grid;place-items:center;font-size:62px;line-height:1;border-radius:50%;background:radial-gradient(circle,#fff6c2 0,#ffd166 52%,rgba(255,209,102,0) 72%)">${cast.icon || "🙂"}</div>`;
    storyName.textContent = cast.name || "";
    storyRole.textContent = cast.role || "";
  } else {
    storyPortrait.innerHTML = story.portrait ? story.portrait(mood) : "";
    storyName.textContent = story.guide?.name || "";
    storyRole.textContent = story.guide?.title || "";
  }
  // 글자가 한 자씩 나타납니다. 한 번 더 누르면 바로 다 보입니다.
  stopStoryTyping();
  const text = fillStory(rawText);
  storyState.fullText = text;
  const reduceMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  if (reduceMotion) {
    storyText.textContent = text;
  } else {
    const chars = [...text];
    let shown = 0;
    storyText.textContent = "";
    sfx("page");
    storyState.typing = setInterval(() => {
      shown += 2;
      if (shown % 6 === 0) sfx("blip");
      storyText.textContent = chars.slice(0, shown).join("");
      if (shown >= chars.length) stopStoryTyping();
    }, 28);
  }
  storyNextButton.textContent = storyState.index === storyState.lines.length - 1 ? "좋아! ▶" : "다음 ▶";
  // 목소리(voice.js)가 이 대사를 읽을 수 있게 알려 줍니다.
  window.dispatchEvent(new CustomEvent("incheon-go:story-line", { detail: { text, who: who || "michu", mood, name: storyName.textContent } }));
}

function playStory(key, lines, onDone, { replay = false } = {}) {
  const seenKey = `${gameMode}:${key}`;
  if (!Array.isArray(lines) || lines.length === 0 || (!replay && save.storySeen.includes(seenKey)) || storyState) {
    onDone?.();
    return;
  }
  if (!replay) {
    save.storySeen.push(seenKey);
    persist();
  }
  storyState = { lines, index: 0, onDone };
  // 이 장면에 나오는 인물 얼굴을 미리 불러 둬요(첫 대사에서 얼굴이 빈 동그라미로 보이지 않게)
  for (const [mood, , who] of lines) {
    const c = who ? story.cast?.[who] : null;
    const src = c && (c.moods?.[mood] || c.image);
    if (src) { const im = new Image(); im.decoding = "async"; im.src = src; }
  }
  // 만남 장면(meet:미션 id)에 따로 정한 그림이 없으면 그 미션의 장면 그림을 씁니다.
  const meetArt = /^(meet|after):/.test(key) ? story.scenes?.[key.slice(key.indexOf(":") + 1)]?.image : "";
  // 랜드마크가 풀린 뒤 장면(landmark:id)에 따로 정한 그림이 없으면 그 랜드마크의 카드 그림을 씁니다.
  const landmarkArt = key.startsWith("landmark:") && landmarkById.has(key.slice(9)) ? cards.imageUrl(key.slice(9)) : "";
  const artSrc = story.art?.[key] || meetArt || landmarkArt || "";
  if (showStoryVideo(story.videos?.[key], artSrc)) storyArt.hidden = true;
  else showArt(storyArt, artSrc);
  // scene.focus: 그림이 넓게 잘려 보일 때 꼭 보여야 할 곳 (예: "center 15%" = 위쪽을 살림)
  storyArt.style.objectPosition = (meetArt && story.scenes?.[key.slice(key.indexOf(":") + 1)]?.focus) || "";
  // 만남·뒷이야기 장면은 그 장면 글에 맞는 배경 소리(파도, 기차, 사람들 소리 …)를 깝니다.
  const sceneForSound = /^(meet|after):/.test(key) ? story.scenes?.[key.slice(key.indexOf(":") + 1)] : null;
  window.IncheonSound?.ambience(sceneForSound ? `${sceneForSound.when || ""} ${sceneForSound.text || ""}` : null);
  renderStoryLine();
  storyBox.hidden = false;
  window.IncheonSound?.duck(true);
  if (key.startsWith("epilogue:")) sfx("ember");
}

function advanceStory({ skip = false } = {}) {
  if (!storyState) return;
  if (!skip && storyState.typing) {
    stopStoryTyping({ finish: true });
    return;
  }
  stopStoryTyping();
  storyState.index += 1;
  if (!skip && storyState.index < storyState.lines.length) {
    renderStoryLine();
    return;
  }
  const { onDone } = storyState;
  storyState = null;
  storyBox.hidden = true;
  window.IncheonSound?.duck(false);
  window.IncheonSound?.ambience(null);
  window.setTimeout(checkAchievements, 800);
  storyArt.hidden = true;
  storyVideo.pause();
  storyVideo.hidden = true;
  window.dispatchEvent(new CustomEvent("incheon-go:story-end"));
  onDone?.();
}

// 여러 장면을 차례로 보여 준 뒤 onDone 을 부릅니다.
function playStoryChain(steps, onDone) {
  const [next, ...rest] = steps;
  if (!next) {
    onDone?.();
    return;
  }
  playStory(next[0], next[1], () => playStoryChain(rest, onDone));
}

function playChapterPrologue({ firstLaunch = false } = {}) {
  if (!document.body.classList.contains("game-active")) return;
  const chapter = getActiveChapter();
  const key = `chapter:${chapter.id}`;
  const lines = story.chapters?.[chapter.id]?.prologue;
  const fresh = lines?.length && !storyState && !save.storySeen.includes(`${gameMode}:${key}`);
  // 맨 처음 시작할 때: 지역 이야기 끝에 바로 첫 미션을 열어 줘요(지도 탐험만. 현장 탐험은 그곳에 가야 열려요).
  const after = () => {
    if (!firstLaunch || gameMode !== "map" || storyState || quizState) { nudgeWalk(); return; }
    const next = getNextRequiredMission(chapter.id);
    if (next) openMission(missions.indexOf(next)); else nudgeWalk();
  };
  const tell = () => playStory(key, lines, fresh ? after : nudgeWalk);
  // 처음 가는 지역이면 미추가 그 지역으로 날아가는 장면(three.js) 뒤에 첫 이야기.
  // 맨 처음 시작할 때는 바로 앞의 여는 장면이 같은 인천 지도를 보여 주므로 날아가는 장면은 건너뛰어요.
  if (fresh && !firstLaunch) playCinematic("playRegionFlyover", chapter.id, tell);
  else tell();
}

// ---------------------------------------------------------------------------
// 현장 탐험 모드: 실제로 그 장소에 도착해야 미션이 열립니다.
// ---------------------------------------------------------------------------
function distanceMeters([lng1, lat1], [lng2, lat2]) {
  const rad = Math.PI / 180;
  const x = (lng2 - lng1) * rad * Math.cos(((lat1 + lat2) / 2) * rad);
  const y = (lat2 - lat1) * rad;
  return Math.hypot(x, y) * 6371000;
}

function formatDistance(meters) {
  if (meters < 1000) return `${Math.max(10, Math.round(meters / 10) * 10)} m`;
  return `${(meters / 1000).toFixed(meters < 10000 ? 1 : 0)} km`;
}

// 미션을 풀려면 가야 하는 곳. 랜드마크 미션은 그 건물, 지역 미션은 그 지역 안 어디든.
function getMissionSite(mission) {
  if (mission.landmark) {
    const landmark = landmarkById.get(mission.landmark);
    const checkin = landmark.checkin || {};
    return {
      key: landmark.id,
      name: checkin.name || landmark.name,
      center: checkin.center || landmark.center,
      radius: checkin.radiusM ?? DEFAULT_CHECKIN_RADIUS_M,
    };
  }
  const chapter = chapterById.get(mission.chapter);
  return {
    key: `area:${chapter.id}`,
    name: `${chapter.name} 지역`,
    center: chapter.center,
    radius: (chapter.fieldRadiusKm ?? 2) * 1000,
  };
}

function checkFieldSite(site) {
  if (!fieldPosition) return { site, distance: null, inRange: false };
  const distance = distanceMeters(fieldPosition.center, site.center);
  // GPS 오차만큼은 봐줍니다(최대 50 m).
  const tolerance = Math.min(fieldPosition.accuracy || 0, 50);
  return { site, distance, inRange: distance <= site.radius + tolerance };
}

// 지도 탐험에서는 항상 풀 수 있고, 현장 탐험에서는 도착해야 풀 수 있습니다.
// 이미 푼 미션은 어디서든 다시 볼 수 있습니다.
function canPlayMissionHere(mission) {
  if (gameMode !== "field" || isMissionComplete(mission.id)) return true;
  return checkFieldSite(getMissionSite(mission)).inRange;
}

function getFieldTargets() {
  const sites = new Map();
  missions.forEach((mission) => {
    if (isMissionComplete(mission.id) || !isMissionUnlocked(mission)) return;
    const site = getMissionSite(mission);
    if (!sites.has(site.key)) sites.set(site.key, site);
  });
  return [...sites.values()].map(checkFieldSite);
}

function describeFieldError() {
  if (fieldError === "insecure") return "이 주소에서는 위치를 쓸 수 없어요. https 주소로 접속해야 해요.";
  if (fieldError === "denied") return "위치 권한이 꺼져 있어요. 브라우저 설정에서 위치를 허용해 주세요.";
  if (fieldError === "unavailable") return "위치를 찾지 못했어요. 하늘이 보이는 곳에서 다시 시도해 주세요.";
  return "";
}

function renderFieldHud() {
  // 현장 관찰 미션(field-notes.js)이 '지금 도착한 곳'을 다시 확인하게 알려 줍니다.
  window.setTimeout(() => window.dispatchEvent(new CustomEvent("incheon-go:field-update")), 0);
  const active = gameMode === "field" && document.body.classList.contains("game-active");
  fieldHud.hidden = !active;
  missionPanel.classList.remove("arrived");
  if (!active) return;
  fieldHud.classList.remove("located", "in-range", "error");
  fieldLocateButton.hidden = !fieldPosition;

  if (!fieldPosition) {
    if (fieldError) {
      fieldHud.classList.add("error");
      fieldTitle.textContent = "위치를 사용할 수 없어요";
      fieldDetail.textContent = describeFieldError();
    } else {
      fieldTitle.textContent = "현장 탐험";
      fieldDetail.textContent = FIELD_TEST ? "점검 모드: 지도를 눌러 내 위치를 정하세요 (기록은 저장되지 않아요)" : "내 위치를 찾는 중이에요";
    }
    return;
  }

  const targets = getFieldTargets().sort((a, b) => a.distance - b.distance);
  const here = targets.filter((target) => target.inRange);
  if (here.length > 0) {
    fieldHud.classList.add("in-range");
    missionPanel.classList.add("arrived");
    fieldTitle.textContent = `${here.map((target) => target.site.name).join(" · ")} 도착!`;
    fieldDetail.textContent = "미션이 열렸어요. 아래 버튼을 눌러요";
  } else if (targets.length > 0) {
    fieldHud.classList.add("located");
    fieldTitle.textContent = `가장 가까운 곳 · ${targets[0].site.name}`;
    fieldDetail.textContent = `${formatDistance(targets[0].distance)} 남았어요 · 걸을 땐 앞을 봐요`;
  } else {
    fieldHud.classList.add("located");
    fieldTitle.textContent = "현장 탐험 완료";
    fieldDetail.textContent = "열려 있는 미션을 모두 풀었어요";
  }
}

function onFieldPositionChange() {
  renderFieldHud();
  positionSiteMarkers();
  // 도착하거나 벗어난 곳이 바뀔 때만 목록을 다시 그립니다.
  const signature = getFieldTargets().filter((target) => target.inRange).map((target) => target.site.key).join("|");
  if (signature === fieldRangeSignature) {
    renderSiteMarkers();
    return;
  }
  const arrived = signature && signature !== fieldRangeSignature;
  fieldRangeSignature = signature;
  renderMissionUI();
  if (arrived && navigator.vibrate) navigator.vibrate(120);
}

function startFieldTracking() {
  if (fieldWatchId !== null || FIELD_TEST) return;
  if (!("geolocation" in navigator) || !window.isSecureContext) {
    fieldError = "insecure";
    renderFieldHud();
    return;
  }
  fieldError = null;
  fieldWatchId = navigator.geolocation.watchPosition(
    (position) => {
      fieldError = null;
      fieldPosition = {
        center: [position.coords.longitude, position.coords.latitude],
        accuracy: position.coords.accuracy,
      };
      onFieldPositionChange();
    },
    (error) => {
      fieldError = error.code === error.PERMISSION_DENIED ? "denied" : "unavailable";
      if (error.code === error.PERMISSION_DENIED) fieldPosition = null;
      onFieldPositionChange();
    },
    { enableHighAccuracy: true, maximumAge: 5000, timeout: 20000 }
  );
}

function stopFieldTracking() {
  if (fieldWatchId !== null) navigator.geolocation.clearWatch(fieldWatchId);
  fieldWatchId = null;
  fieldPosition = null;
  fieldRangeSignature = "";
}

function renderModeUI() {
  document.body.classList.toggle("field-mode", gameMode === "field");
  document.querySelectorAll("[data-game-mode]").forEach((button) => {
    button.classList.toggle("active", button.dataset.gameMode === gameMode);
  });
  modeSwitchButton.textContent = gameMode === "field" ? "지도 탐험으로 바꾸기" : "현장 탐험으로 바꾸기";
}

function setGameMode(mode) {
  if (mode !== "map" && mode !== "field") return;
  gameMode = mode;
  completedMissionIds = completedByMode[mode];
  persist();
  renderModeUI();
  if (mode === "field" && document.body.classList.contains("game-active")) startFieldTracking();
  if (mode === "map") stopFieldTracking();
  renderMissionUI();
  renderFieldHud();
  syncLandmarkStates();
  updateRestorationMask();
}

function showFieldLocked(mission) {
  const { site, distance } = checkFieldSite(getMissionSite(mission));
  quizState = null;
  quizCard.classList.remove("success");
  closeQuizButton.hidden = false;
  quizStep.textContent = "현장 탐험 · 아직 잠겨 있어요";
  quizIcon.textContent = "⌖";
  quizTitle.textContent = `${site.name}에 도착하면 열려요`;
  quizStory.textContent = distance === null
    ? (describeFieldError() || "내 위치를 찾고 있어요. 잠시만 기다려 주세요.")
    : `지금은 ${formatDistance(distance)} 떨어져 있어요. ${site.name} 가까이(${formatDistance(site.radius)} 안)에 가면 「${mission.title}」 미션이 열립니다.`;
  quizFeedback.textContent = "이동할 때는 화면보다 주변을 먼저 살피고, 선생님이나 보호자와 함께 다녀요.";
  quizFeedback.classList.add("ok");
  quizExplain.hidden = true;
  quizEra.hidden = true;
  quizSource.textContent = "";
  // 위치를 쓸 수 없으면(권한 꺼짐·https 아님·못 찾음) 여기서 바로 지도 탐험으로 바꿀 수 있게 해요 — 막혀서 멈추지 않게
  const noLocation = distance === null && Boolean(fieldError);
  answerOptions.innerHTML = `<button class="answer-button continue" data-field-goto="${site.center.join(",")}" type="button">지도에서 위치 보기 →</button>`
    + (noLocation ? `<button class="answer-button continue" data-switch-map="${missions.indexOf(mission)}" type="button">🗺️ 지도 탐험으로 하기</button>` : "");
  quizModal.hidden = false;
}

// ---------------------------------------------------------------------------
// 지도
// ---------------------------------------------------------------------------
landmarkSparkles.innerHTML = Array.from({ length: 32 }, (_, index) => {
  const angle = ((index * 137.5) % 360) * Math.PI / 180;
  const distance = 92 + (index % 7) * 25;
  const tx = Math.cos(angle) * distance;
  const ty = Math.sin(angle) * distance - 28 - (index % 4) * 10;
  const delay = (index % 8) * .055;
  const size = 4 + (index % 4) * 2;
  return `<span style="--tx:${tx.toFixed(1)}px;--ty:${ty.toFixed(1)}px;--delay:${delay.toFixed(3)}s;--size:${size}px"></span>`;
}).join("");

placeNav.innerHTML = places.map((place, index) => `
  <button class="place-button ${index === 0 ? "active" : ""}" data-place="${place.id}" type="button">
    <span class="place-index">${String(index + 1).padStart(2, "0")}</span>
    <span class="place-name">${place.name}</span>
    <span class="place-arrow">›</span>
  </button>
`).join("");

if (!window.maplibregl) {
  loading.classList.add("hidden");
  errorCard.hidden = false;
  throw new Error("이 브라우저는 WebGL 지도를 지원하지 않습니다.");
}

const mapOptions = {
  style: "https://tiles.openfreemap.org/styles/bright",
  center: overviewPlace.center,
  zoom: overviewPlace.zoom,
  pitch: overviewPlace.pitch,
  bearing: overviewPlace.bearing,
  minZoom: 8.5,
  maxZoom: 20,
  maxPitch: 85,
  maxBounds: INCHEON_BOUNDS,
  antialias: true,
  canvasContextAttributes: { antialias: true },
  // 지도 두 장(무채색·컬러)을 겹쳐 그려서, 화면 밀도가 아주 높은 태블릿·휴대폰에서는 해상도를 조금 낮춰 버벅임을 줄여요.
  pixelRatio: Math.min(window.devicePixelRatio || 1, matchMedia("(pointer: coarse)").matches ? 1.5 : 2),
};

const map = new maplibregl.Map({ ...mapOptions, container: "map", hash: false });
const colorMap = new maplibregl.Map({
  ...mapOptions,
  container: "color-map",
  interactive: false,
  attributionControl: false,
});

// landmarks-3d.js 가 사용하는 연결점
window.incheonGo = {
  // 현장 관찰 미션(field-notes.js): 지금 대원 id, 지금 도착해 있는 랜드마크, 카드 바로 열기
  getProfileId: () => profiles.current,
  landmarksHere: () => {
    if (gameMode !== "field" || !fieldPosition) return [];
    return landmarks.filter((l) => checkFieldSite(getMissionSite({ landmark: l.id })).inRange).map((l) => l.id);
  },
  openCard: (id) => { if (quizState || storyState) return; openAlbum(); showCardDetail(id); },
  // 모둠 결과 코드(share.js): 지역별로 푼 미션 수, 자주 틀린 미션(오답 노트)
  getChapterCounts: () => Object.fromEntries(chapters.map((c) => [c.id, getChapterMissions(c.id).filter((m) => completedByMode.map.has(m.id) || completedByMode.field.has(m.id)).length])),
  getWrongTop: (n = 5) => Object.entries(save.wrongNotes || {}).sort((a, b) => (b[1].n || 0) - (a[1].n || 0)).slice(0, n).map(([id, v]) => ({ id, n: v.n || 1 })),
  map,
  colorMap,
  landmarks,
  isLandmarkRestored,
  getSave: () => JSON.parse(JSON.stringify(save)),
  // 읽어 주기(voice.js): 초등 3~4학년은 처음부터 읽어 주기를 켜요.
  getGrade: () => save.player.grade,
  // 갤러리(gallery.js)가 현장 인증을 확인할 때 씁니다.
  getFieldStatus: () => ({ mode: gameMode, test: FIELD_TEST, position: fieldPosition ? { center: [...fieldPosition.center], accuracy: fieldPosition.accuracy } : null }),
  distanceMeters: (a, b) => distanceMeters(a, b),
  // 학급 협동 목표(gallery.js)가 보내는 내 진행 숫자. 미션 내용이나 위치는 보내지 않습니다.
  getProgressSummary: () => ({
    missions: new Set([...completedByMode.map, ...completedByMode.field]).size,
    cards: getOwnedCardCount(),
    gold: getGoldCardCount(),
    embers: chapters.filter((c) => isStorySeen(`epilogue:${c.id}`)).length,
    stars: landmarks.reduce((sum, landmark) => sum + getCardState(landmark).stars, 0),
    events: missions.filter((m) => m.event && (completedByMode.map.has(m.id) || completedByMode.field.has(m.id))).length,
    rainbow: getRainbowCardCount(),
    observations: window.IncheonFieldNotes?.count() || 0,
    myEmber: Boolean(save.myEmber),
  }),
  // 이어하기 코드(share.js): 지금 대원의 이름, 받은 기록으로 대원을 만들거나 바꿉니다.
  getProfileName: () => getCurrentProfile().name || "",
  // 3D 미추(michu-3d.js)가 떠 있을 자리: 지금 지역에서 다음에 풀 수 있는 미션의 랜드마크, 없으면 지역 가운데.
  // 미추 말풍선(michu-3d.js): 다음에 풀 미션 이름과 장소. openGuideMission 은 그 미션을 엽니다.
  getGuideInfo: () => {
    const chapter = getActiveChapter();
    const open = getChapterMissions(chapter.id).filter((m) => !isMissionComplete(m.id) && isMissionUnlocked(m));
    const next = open.find((m) => m.required && m.landmark) || open.find((m) => m.required) || open[0];
    if (!next) return null;
    const place = next.landmark ? landmarkById.get(next.landmark)?.name : chapter.name;
    return { id: next.id, title: next.title, place: place || "", hint: story.scenes?.[next.id]?.when || next.subtitle || "" };
  },
  openGuideMission: (id) => {
    const index = missions.findIndex((m) => m.id === id);
    if (index >= 0 && !quizState && !storyState) openMission(index);
  },
  // 다음에 풀 미션의 랜드마크 id(교통 '여행' 탭의 가고 싶은 곳 기본값)
  getNextLandmarkId: () => {
    const open = getChapterMissions(getActiveChapter().id).filter((m) => !isMissionComplete(m.id) && isMissionUnlocked(m));
    return (open.find((m) => m.required && m.landmark) || open.find((m) => m.landmark))?.landmark || null;
  },
  getGuideTarget: () => {
    const chapter = getActiveChapter();
    const open = getChapterMissions(chapter.id).filter((m) => !isMissionComplete(m.id) && isMissionUnlocked(m));
    const next = open.find((m) => m.required && m.landmark) || open.find((m) => m.landmark);
    return (next && landmarkById.get(next.landmark)?.center) || chapter.center;
  },
  importProfile(name, data) {
    const clean = String(name || "").trim().slice(0, 12) || "이어온 대원";
    let profile = profiles.list.find((p) => p.name === clean);
    if (!profile) {
      const current = getCurrentProfile();
      profile = !current.name && !hasAnyProgress() ? current : { id: `p${Date.now().toString(36)}`, name: clean };
      profile.name = clean;
      if (!profiles.list.includes(profile)) profiles.list.push(profile);
    }
    // 예전 이어하기 코드에는 '등불 잇기' 이야기를 봤는지가 없어요. 이미 이어질 수 있는 것은 본 것으로 쳐서, 다음 미션 때 한꺼번에 다시 나오지 않게 해요.
    const oldCode = data.bridgesUnknown; delete data.bridgesUnknown;
    if (oldCode) for (const m of ["map", "field"]) for (const b of story.bridges || []) {
      const seen = data.storySeen || (data.storySeen = []);
      if ((b.needs || []).every((k) => seen.includes(`${m}:${k}`)) && !seen.includes(`${m}:bridge:${b.id}`)) seen.push(`${m}:bridge:${b.id}`);
    }
    // 이 기기에 같은 대원의 기록이 이미 있으면 덮어쓰지 않고 합쳐요 — 옛 코드를 다시 찍어도 그 뒤에 푼 미션·오답 노트가 지워지지 않게
    let local = null;
    try { local = JSON.parse(localStorage.getItem(getSaveKey(profile.id)) || "null"); } catch { local = null; }
    const localHasProgress = local && typeof local === "object" && ((local.completed || []).length || (local.completedField || []).length);
    if (localHasProgress) data = mergeSaves(local, data);
    if (!FIELD_TEST) try { localStorage.setItem(getSaveKey(profile.id), JSON.stringify(data)); } catch { /* 저장할 수 없으면 이번 접속에서만 적용됩니다 */ }
    persistProfiles();
    switchProfile(profile.id);
    return clean;
  },
};

map.addControl(new maplibregl.NavigationControl({ visualizePitch: true, showCompass: true }), "top-right");
map.addControl(new maplibregl.ScaleControl({ unit: "metric", maxWidth: 110 }), "bottom-right");

const groupedReplacementRebuilders = [];

// 지도 글자 정리: 가게·식당 이름(poi)과 번지수는 숨겨요 — 아이들이 찾는 랜드마크 표지와 겹쳐 어지럽지 않게(역·정류장 이름은 남겨요)
function hideMapClutter(m) {
  try { for (const l of m.getStyle()?.layers || []) if ((/^poi/.test(l.id) && !/transit|rail|station/.test(l.id)) || /housenumber/.test(l.id)) m.setLayoutProperty(l.id, "visibility", "none"); } catch { /* 그대로 */ }
}
map.on("load", async () => {
  hideMapClutter(map);
  addBuildingLayer(map, "incheon-buildings-3d", "openfreemap-3d", false);
  addHighlightLayer(map, "openfreemap-3d");
  addGroupedBuildingReplacements(map, "openfreemap-3d", false, "incheon-buildings-3d");
  await addIncheonFocus();
  addFootprintMask(map);
  mapReady = true;
  syncLandmarkStates();
  loading.classList.add("hidden");
  updateGameStatus();
  updateReadout();
  syncColorMap();
  updateRestorationMask();
  positionSiteMarkers();
});

colorMap.on("load", () => {
  hideMapClutter(colorMap);
  addBuildingLayer(colorMap, "restored-buildings-3d", "color-buildings-source", true);
  addHighlightLayer(colorMap, "color-buildings-source");
  addGroupedBuildingReplacements(colorMap, "color-buildings-source", true, "restored-buildings-3d");
  addFootprintMask(colorMap);
  colorMapReady = true;
  syncLandmarkStates();
  syncColorMap();
  updateRestorationMask();
});

map.on("error", (event) => {
  console.warn("Map warning:", event.error || event);
  if (!map.loaded() && !loading.classList.contains("hidden")) {
    setTimeout(() => {
      if (!map.loaded()) {
        loading.classList.add("hidden");
        errorCard.hidden = false;
      }
    }, 7000);
  }
});

const GREY_PALETTE = [0, "#d9e0dc", 25, "#c6d5ce", 70, "#91b2a3", 150, "#5e927c", 320, "#c7ff58"];
const COLOR_PALETTE = [0, "#e8eee9", 30, "#bdd7ca", 80, "#7fb9a0", 170, "#45a879", 320, "#c7ff58"];

function getExtrusionPaint(restoredPalette) {
  return {
    "fill-extrusion-color": [
      "interpolate", ["linear"], ["coalesce", ["get", "render_height"], 12],
      ...(restoredPalette ? COLOR_PALETTE : GREY_PALETTE),
    ],
    "fill-extrusion-height": [
      "interpolate", ["linear"], ["zoom"],
      12.7, 0,
      13.65, ["coalesce", ["get", "render_height"], 10],
    ],
    "fill-extrusion-base": ["coalesce", ["get", "render_min_height"], 0],
    "fill-extrusion-opacity": restoredPalette ? 0.98 : 0.96,
    "fill-extrusion-vertical-gradient": true,
  };
}

function getFirstLabelLayerId(targetMap) {
  return targetMap.getStyle().layers.find(
    (layer) => layer.type === "symbol" && layer.layout && layer.layout["text-field"]
  )?.id;
}

function addBuildingLayer(targetMap, layerId, sourceId, restoredPalette) {
  if (!targetMap.getSource(sourceId)) {
    targetMap.addSource(sourceId, { type: "vector", url: "https://tiles.openfreemap.org/planet" });
  }
  targetMap.addLayer({
    id: layerId,
    type: "fill-extrusion",
    source: sourceId,
    "source-layer": "building",
    minzoom: 12.7,
    filter: getLandmarkBuildingFilter(targetMap),
    paint: getExtrusionPaint(restoredPalette),
  }, getFirstLabelLayerId(targetMap));
}

function getRestoredLandmarksWithMap() {
  return landmarks.filter((landmark) => landmark.map && isLandmarkRestored(landmark.id));
}

// 해방된 랜드마크 자리의 단순한 지도 건물을 숨겨 3D 모델과 겹치지 않게 합니다.
// MapLibre 의 within 은 건물 같은 면에는 쓸 수 없어서, 랜드마크 터(clearing·site) 안에 드는 건물의 id 를
// 지도 타일에서 직접 찾아 모아 둡니다(addGroupedBuildingReplacements 의 rebuild).
const siteBuildingIds = new WeakMap(); // 지도 → Set(건물 id)
function getLandmarkBuildingFilter(targetMap) {
  const filters = ["all", STANDARD_BUILDING_FILTER];
  const hiddenIds = [...(siteBuildingIds.get(targetMap) || [])];
  getRestoredLandmarksWithMap().forEach(({ map: mapOptionsForLandmark }) => {
    hiddenIds.push(
      ...(mapOptionsForLandmark.hideFeatureIds || []),
      ...(mapOptionsForLandmark.groupedFeatureIds || [])
    );
  });
  if (hiddenIds.length > 0) filters.push(["!", ["match", ["id"], [...new Set(hiddenIds)], true, false]]);
  return filters;
}

function isPolygonInsideClearing(polygonCoordinates, [west, south, east, north], site = null) {
  const ring = polygonCoordinates?.[0] || [];
  if (ring.length === 0) return false;
  // 꼭짓점 전부가 아니라 중심점으로 판단합니다. 범위를 살짝 벗어난 날개 건물도
  // 랜드마크의 일부로 보고 함께 숨기기 위해서입니다.
  const pointCount = ring.length > 1 ? ring.length - 1 : ring.length;
  const [lngTotal, latTotal] = ring.slice(0, pointCount).reduce(
    ([lngSum, latSum], [lng, lat]) => [lngSum + lng, latSum + lat],
    [0, 0]
  );
  const lng = lngTotal / pointCount;
  const lat = latTotal / pointCount;
  if (lng < west || lng > east || lat < south || lat > north) return false;
  if (!site) return true;
  // site: 모형이 실제로 덮는 터의 테두리들 [[[경도, 위도], …], …]. 네모(clearing) 안이라도 터 밖의 옆 건물은 남겨요.
  return site.some((ring) => {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [xi, yi] = ring[i], [xj, yj] = ring[j];
      if (yi > lat !== yj > lat && lng < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  });
}

// OpenFreeMap 은 높이가 같은 건물을 하나의 MultiPolygon 으로 묶습니다. 랜드마크와
// 묶인 feature 를 통째로 숨긴 뒤, 랜드마크가 아닌 건물만 따로 다시 그립니다.
function addGroupedBuildingReplacements(targetMap, vectorSourceId, restoredPalette, buildingLayerId) {
  const sourceId = "landmark-grouped-building-replacements";
  const firstLabel = getFirstLabelLayerId(targetMap);

  targetMap.addSource(sourceId, { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  targetMap.addLayer({
    id: `${sourceId}-fill`,
    type: "fill",
    source: sourceId,
    maxzoom: 13.65,
    paint: {
      "fill-color": restoredPalette ? "#d3e6dc" : "#d9e0dc",
      "fill-opacity": 1,
      "fill-antialias": false,
    },
  }, firstLabel);
  targetMap.addLayer({
    id: `${sourceId}-3d`,
    type: "fill-extrusion",
    source: sourceId,
    minzoom: 12.7,
    paint: getExtrusionPaint(restoredPalette),
  }, firstLabel);

  let lastSignature = "";
  const rebuild = () => {
    // 화면 가까이에 있는 터만 살펴요
    const bounds = targetMap.getBounds();
    const active = getRestoredLandmarksWithMap().filter(({ map: options }) => options.clearing
      && options.clearing[0] < bounds.getEast() + 0.004 && options.clearing[2] > bounds.getWest() - 0.004
      && options.clearing[1] < bounds.getNorth() + 0.004 && options.clearing[3] > bounds.getSouth() - 0.004);
    const known = new Set(getRestoredLandmarksWithMap().flatMap(({ map: options }) => [...(options.groupedFeatureIds || []), ...(options.hideFeatureIds || [])]));
    const found = siteBuildingIds.get(targetMap) || new Set();
    const foundBefore = found.size;
    const replacements = [];
    const seen = new Set();

    if (active.length > 0 && targetMap.getZoom() > 12.5) {
      let sourceFeatures;
      try {
        sourceFeatures = targetMap.querySourceFeatures(vectorSourceId, { sourceLayer: "building" });
      } catch {
        return;
      }
      const inSite = (polygonCoordinates) => active.some(({ map: options }) => isPolygonInsideClearing(polygonCoordinates, options.clearing, options.site));
      const parts = sourceFeatures.filter((feature) => feature.id != null && !(feature.properties?.hide_3d)).map((feature) => ({
        feature, id: Number(feature.id),
        polygons: feature.geometry.type === "MultiPolygon" ? feature.geometry.coordinates : [feature.geometry.coordinates],
      }));
      parts.forEach((part) => {
        if (!known.has(part.id) && !found.has(part.id) && part.polygons.some(inSite)) found.add(part.id);
      });
      parts.forEach(({ feature, id, polygons }) => {
        if (!found.has(id) && !(known.has(id) && active.some(({ map: options }) => options.groupedFeatureIds?.includes(id)))) return;
        polygons.forEach((polygonCoordinates) => {
          if (inSite(polygonCoordinates)) return;
          const key = `${id}:${JSON.stringify(polygonCoordinates)}`;
          if (seen.has(key)) return;
          seen.add(key);
          replacements.push({
            type: "Feature",
            properties: { ...feature.properties },
            geometry: { type: "Polygon", coordinates: polygonCoordinates },
          });
        });
      });
    }
    siteBuildingIds.set(targetMap, found);
    if (found.size !== foundBefore) applyLandmarkMapState(targetMap, buildingLayerId);

    const signature = [...seen].sort().join("|");
    if (signature === lastSignature) return;
    lastSignature = signature;
    targetMap.getSource(sourceId)?.setData({ type: "FeatureCollection", features: replacements });
  };

  // 지도가 멈췄을 때, 그리고 건물 타일이 새로 들어왔을 때(움직이는 모형 때문에 지도가 멈추지 않아도) 다시 골라요
  let soon = 0;
  targetMap.on("idle", rebuild);
  targetMap.on("sourcedata", (event) => {
    if (event.sourceId !== vectorSourceId || !event.tile || soon) return;
    soon = setTimeout(() => { soon = 0; rebuild(); }, 220);
  });
  groupedReplacementRebuilders.push(rebuild);
  rebuild();
}

// 3D 모델이 아직 없는 랜드마크는 지도 건물 자체를 금빛으로 칠해 해방을 표현합니다.
// 지도 타일에서 해당 건물의 외곽선을 찾아 살짝 키운 금빛 건물을 그 위에 덧씌웁니다.
// (MapLibre 의 within 필터는 건물 같은 면에는 쓸 수 없어 직접 골라냅니다.)
const highlightRebuilders = [];

function scalePolygon(polygonCoordinates, factor) {
  const ring = polygonCoordinates[0];
  const count = ring.length > 1 ? ring.length - 1 : ring.length;
  const [cx, cy] = ring.slice(0, count).reduce(([x, y], [lng, lat]) => [x + lng / count, y + lat / count], [0, 0]);
  return polygonCoordinates.map((part) => part.map(([lng, lat]) => [cx + (lng - cx) * factor, cy + (lat - cy) * factor]));
}

function addHighlightLayer(targetMap, vectorSourceId) {
  const sourceId = "landmark-highlight";
  targetMap.addSource(sourceId, { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  targetMap.addLayer({
    id: "landmark-highlight-3d",
    type: "fill-extrusion",
    source: sourceId,
    minzoom: 12.7,
    paint: {
      "fill-extrusion-color": "#ffd166",
      "fill-extrusion-height": ["+", ["coalesce", ["get", "render_height"], 12], 1.2],
      "fill-extrusion-base": 0,
      "fill-extrusion-opacity": 0.97,
      "fill-extrusion-vertical-gradient": true,
    },
  }, getFirstLabelLayerId(targetMap));

  let lastSignature = "";
  const rebuild = () => {
    const active = getRestoredLandmarksWithMap().filter((landmark) => landmark.map.highlight);
    const features = [];
    const seen = new Set();
    if (active.length > 0) {
      let sourceFeatures;
      try {
        sourceFeatures = targetMap.querySourceFeatures(vectorSourceId, { sourceLayer: "building" });
      } catch {
        return;
      }
      sourceFeatures.forEach((feature) => {
        const polygons = feature.geometry.type === "MultiPolygon"
          ? feature.geometry.coordinates
          : [feature.geometry.coordinates];
        polygons.forEach((polygonCoordinates) => {
          const owner = active.find((landmark) => isPolygonInsideClearing(polygonCoordinates, landmark.map.highlight));
          if (!owner) return;
          const key = `${owner.id}:${JSON.stringify(polygonCoordinates[0].slice(0, 3))}:${polygonCoordinates[0].length}`;
          if (seen.has(key)) return;
          seen.add(key);
          features.push({
            type: "Feature",
            properties: { id: owner.id, render_height: Number(feature.properties.render_height) || 12 },
            geometry: { type: "Polygon", coordinates: scalePolygon(polygonCoordinates, 1.015) },
          });
        });
      });
    }
    const signature = [...seen].sort().join("|");
    if (signature === lastSignature) return;
    lastSignature = signature;
    targetMap.getSource(sourceId)?.setData({ type: "FeatureCollection", features });
  };
  targetMap.on("idle", rebuild);
  highlightRebuilders.push(rebuild);
  rebuild();
}

function getFootprintMaskData() {
  return {
    type: "FeatureCollection",
    features: getRestoredLandmarksWithMap()
      .filter((landmark) => landmark.map.footprintMask)
      .map((landmark) => ({
        type: "Feature",
        properties: { id: landmark.id },
        geometry: landmark.map.footprintMask,
      })),
  };
}

function addFootprintMask(targetMap) {
  targetMap.addSource("landmark-footprint-mask", { type: "geojson", data: getFootprintMaskData() });
  targetMap.addLayer({
    id: "landmark-footprint-mask",
    type: "fill",
    source: "landmark-footprint-mask",
    paint: { "fill-color": "#f7eae6", "fill-opacity": 1, "fill-antialias": false },
  });
}

function applyLandmarkMapState(targetMap, buildingLayerId) {
  const landmarkFilter = getLandmarkBuildingFilter(targetMap);
  const anyDetailedLandmark = getRestoredLandmarksWithMap().length > 0;
  if (targetMap.getLayer(buildingLayerId)) targetMap.setFilter(buildingLayerId, landmarkFilter);
  // 하늘(sky.js)·교통(transit-live.js)이 얹은 지붕 덮개도 같이 가려요. 안 그러면 숨긴 건물의 지붕만 공중에 떠요.
  ["sky-roof-", "tl-roof-"].forEach((prefix) => {
    if (targetMap.getLayer(prefix + buildingLayerId)) targetMap.setFilter(prefix + buildingLayerId, landmarkFilter);
  });

  // 기본 지도 스타일의 2D 건물 면도 랜드마크가 해방된 뒤에만 가립니다.
  ["building", "building-top"].forEach((layerId) => {
    if (!targetMap.getLayer(layerId)) return;
    targetMap.setFilter(layerId, anyDetailedLandmark ? landmarkFilter : null);
  });
  targetMap.getSource("landmark-footprint-mask")?.setData(getFootprintMaskData());
}

// 미션 진행 상황을 지도와 3D 레이어에 반영합니다. reveal 에 랜드마크 id 를 주면 등장 연출을 합니다.
function syncLandmarkStates({ reveal = null } = {}) {
  [map, colorMap].forEach((target) => siteBuildingIds.get(target)?.clear()); // 되찾은 곳이 바뀌었으니 터 안의 건물을 다시 찾아요
  if (mapReady) applyLandmarkMapState(map, "incheon-buildings-3d");
  if (colorMapReady) applyLandmarkMapState(colorMap, "restored-buildings-3d");
  groupedReplacementRebuilders.forEach((rebuild) => rebuild());
  highlightRebuilders.forEach((rebuild) => rebuild());
  landmarks.forEach((landmark) => {
    const restored = isLandmarkRestored(landmark.id);
    window.dispatchEvent(new CustomEvent("incheon-go:landmark-state", {
      detail: { id: landmark.id, restored, reveal: restored && reveal === landmark.id },
    }));
  });
  renderSiteMarkers();
}

async function addIncheonFocus() {
  try {
    const response = await fetch(INCHEON_BOUNDARY_URL);
    if (!response.ok) throw new Error(`경계 응답 오류: ${response.status}`);
    const provinces = await response.json();
    const incheon = provinces.features.find((feature) =>
      feature.properties?.name === "인천광역시" || feature.properties?.name_eng === "Incheon"
    );
    if (!incheon) throw new Error("인천 경계를 찾지 못했습니다.");
    const outsideIncheon = {
      type: "FeatureCollection",
      features: provinces.features.filter((feature) => feature !== incheon),
    };

    map.addSource("incheon-boundary", { type: "geojson", data: incheon });
    map.addSource("incheon-mask", { type: "geojson", data: outsideIncheon });

    // 바다는 건드리지 않고 인천이 아닌 육지만 차폐해 섬 사이가 끊겨 보이지 않게 한다.
    map.addLayer({
      id: "outside-incheon-mask",
      type: "fill",
      source: "incheon-mask",
      paint: {
        "fill-color": "#07110f",
        "fill-opacity": ["interpolate", ["linear"], ["zoom"], 9, 0.36, 13, 0.54],
      },
    });
    map.addLayer({
      id: "incheon-focus-tint",
      type: "fill",
      source: "incheon-boundary",
      paint: {
        "fill-color": "#c7ff58",
        "fill-opacity": ["interpolate", ["linear"], ["zoom"], 9, 0.08, 13, 0.018],
      },
    });
    map.addLayer({
      id: "incheon-boundary-glow",
      type: "line",
      source: "incheon-boundary",
      paint: {
        "line-color": "rgba(199,255,88,.22)",
        "line-width": ["interpolate", ["linear"], ["zoom"], 9, 7, 15, 11],
        "line-blur": 5,
      },
    });
    map.addLayer({
      id: "incheon-boundary-line",
      type: "line",
      source: "incheon-boundary",
      paint: {
        "line-color": "#c7ff58",
        "line-width": ["interpolate", ["linear"], ["zoom"], 9, 1.1, 15, 2.4],
        "line-opacity": ["interpolate", ["linear"], ["zoom"], 9, 0.92, 15, 0.42],
      },
    });
  } catch (error) {
    console.warn("인천 경계 레이어를 불러오지 못했습니다.", error);
  }
}

// ---------------------------------------------------------------------------
// 지도 위 표지 (챕터 · 랜드마크). 두 지도 위에 따로 얹어 항상 누를 수 있게 합니다.
// ---------------------------------------------------------------------------
const siteMarkers = [];
const meMarker = document.createElement("div");
meMarker.className = "me-marker hidden";
meMarker.setAttribute("aria-label", "내 위치");

function buildSiteMarkers() {
  siteMarkerLayer.append(meMarker);
  chapters.forEach((chapter) => {
    const element = document.createElement("button");
    element.type = "button";
    element.className = "site-marker chapter-marker hidden";
    element.dataset.chapter = chapter.id;
    siteMarkerLayer.append(element);
    siteMarkers.push({ kind: "chapter", chapter, center: chapter.center, element });
  });
  landmarks.forEach((landmark) => {
    const element = document.createElement("button");
    element.type = "button";
    element.className = "site-marker landmark-marker hidden";
    element.dataset.landmark = landmark.id;
    siteMarkerLayer.append(element);
    siteMarkers.push({
      kind: "landmark",
      landmark,
      chapter: chapterById.get(landmark.chapter),
      center: landmark.center,
      element,
    });
  });
}

function renderSiteMarkers() {
  siteMarkers.forEach((marker) => {
    const { element } = marker;
    if (marker.kind === "chapter") {
      const progress = getProgress(getChapterMissions(marker.chapter.id));
      const complete = progress.total > 0 && progress.complete === progress.total;
      element.classList.toggle("restored", complete);
      element.classList.toggle("active", marker.chapter.id === activeChapterId);
      element.innerHTML = `
        <span>${complete ? "복원 완료" : "탐험 지역"}</span>
        <b>${marker.chapter.name}</b>
        <i>${complete ? "색을 되찾았어요" : `복원 ${toPercent(progress)}%`}</i>
      `;
      return;
    }
    const required = getLandmarkRequired(marker.landmark.id);
    const done = countComplete(required);
    const restored = isLandmarkRestored(marker.landmark.id);
    const reachable = isAreaRestored(marker.landmark.chapter);
    let lockedNote = reachable ? `기억 조각 ${done}/${required.length}` : "지역 미션을 먼저 풀어요";
    let inRange = false;
    if (gameMode === "field" && !restored && reachable && required.length > 0) {
      const check = checkFieldSite(getMissionSite(required[0]));
      inRange = check.inRange;
      if (inRange) lockedNote = `도착! 기억 조각 ${done}/${required.length}`;
      else if (check.distance !== null) lockedNote = `여기서 ${formatDistance(check.distance)} · 조각 ${done}/${required.length}`;
      else lockedNote = `직접 가면 열려요 · 조각 ${done}/${required.length}`;
    }
    element.classList.toggle("restored", restored);
    element.classList.toggle("locked", !restored);
    element.classList.toggle("in-range", inRange);
    element.classList.toggle("unreachable", !restored && !reachable);   // 폰에서는 이 표지의 안내 줄(지역 미션을 먼저 풀어요)을 숨겨요
    const walk = marker.landmark.walk;
    const walkFound = walk ? window.IncheonWalk?.found(marker.landmark.id) ?? 0 : 0;
    const restoredNote = walk
      ? `🚶 ${walkFound >= walk.fragments.length ? "기억 조각 다 찾음 ✓" : `걸어 보기 · 조각 ${walkFound}/${walk.fragments.length}`}`
      : marker.landmark.caption || "";
    element.classList.toggle("walkable", restored && Boolean(walk) && walkFound < (walk?.fragments.length ?? 0));
    element.innerHTML = restored
      ? `<span>복원 완료</span><b>${marker.landmark.name}</b><i>${restoredNote}</i>`
      : `<span>${inRange ? "🔓 열렸어요" : reachable ? "기억 찾기" : "🔒 잠김"}</span><b>${marker.landmark.name}</b><i>${lockedNote}</i>`;
  });
  positionSiteMarkers();
}

function positionSiteMarkers() {
  if (!mapReady) return;
  const zoom = map.getZoom();
  const { clientWidth: width, clientHeight: height } = map.getContainer();
  const showMe = gameMode === "field" && Boolean(fieldPosition);
  meMarker.classList.toggle("hidden", !showMe);
  if (showMe) {
    const me = map.project(fieldPosition.center);
    meMarker.style.transform = `translate(${me.x.toFixed(1)}px, ${me.y.toFixed(1)}px)`;
  }
  // 휴대폰 현장 탐험: 위의 표시줄·아래 미션 카드에 겹치는 이름표는 숨깁니다.
  const phoneField = gameMode === "field" && width <= 760;
  const topSafe = phoneField ? 175 : 60;
  const bottomSafe = phoneField ? missionPanel.offsetHeight + 10 : -40;
  // 걷기 모드에서는 땅을 낮게 비스듬히 봐서 먼 곳의 잠긴 이름표가 지평선에 겹겹이 쌓여요.
  // 그럴 때는 화면 가운데에서 가까운 잠긴 이름표(1.5km 안)를 가까운 순서로 3개까지, 서로 겹치지 않는 것만 보여 줍니다.
  // (조감 모드·현장 탐험의 '도착!' 이름표는 그대로 둬요.)
  let nearLocked = null;
  if (currentMode === "walk" && map.getPitch() > 60) {
    const here = map.getCenter().toArray();
    const shown = [];
    siteMarkers
      .filter((marker) => marker.kind === "landmark" && marker.element.classList.contains("locked") && !marker.element.classList.contains("in-range"))
      .map((marker) => [marker, distanceMeters(here, marker.center)])
      .filter(([, meters]) => meters < 1500)
      .sort((a, b) => a[1] - b[1])
      .forEach(([marker]) => {
        if (shown.length >= 3) return;
        const p = map.project(marker.center);
        if (shown.some(({ p: q }) => Math.abs(p.x - q.x) < 170 && Math.abs(p.y - q.y) < 64)) return;
        shown.push({ marker, p });
      });
    nearLocked = new Set(shown.map(({ marker }) => marker));
  }
  siteMarkers.forEach((marker) => {
    const minZoom = marker.chapter?.markerMinZoom ?? 13.4;
    const zoomOk = marker.kind === "chapter" ? zoom < minZoom : zoom >= minZoom;
    const point = map.project(marker.center);
    const onScreen = point.x > -40 && point.x < width + 40 && point.y > topSafe && point.y < height - bottomSafe;
    const crowded = nearLocked && marker.element.classList.contains("locked") && !marker.element.classList.contains("in-range") && !nearLocked.has(marker);
    const visible = zoomOk && onScreen && !crowded;
    marker.element.classList.toggle("hidden", !visible);
    marker.box = null;
    if (visible) {
      let anchor = "translate(-50%, -100%) translateY(-10px)";
      let dx = -0.5, dy = -10;   // 이름표 상자의 자리(겹침 검사용): 가로는 너비의 몇 배, 세로는 위로 몇 px
      if (marker.kind === "landmark") {
        if (isLandmarkRestored(marker.landmark.id)) {
          // 해방된 랜드마크의 이름표는 건물을 가리지 않도록 지붕 위쪽에 띄웁니다.
          const metersPerPixel = (78271.517 * Math.cos(marker.center[1] * Math.PI / 180)) / 2 ** zoom;
          const lift = Math.min(300, ((marker.landmark.height || 0) * Math.sin(map.getPitch() * Math.PI / 180)) / metersPerPixel);
          anchor = `translate(-50%, -100%) translateY(${(-lift - 16).toFixed(1)}px)`;
          dy = -lift - 16;
        } else {
          anchor = "translate(-100%, -100%) translate(-10px, -8px)";
          dx = -1; dy = -8;
        }
      }
      marker.element.style.transform = `translate(${point.x.toFixed(1)}px, ${point.y.toFixed(1)}px) ${anchor}`;
      marker.box = { point, dx, dy };
    }
  });
  hideOverlappingMarkers(width, height);
}

// 랜드마크 이름표가 서로 겹치면 덜 중요한 쪽을 숨겨요(읽을 수 없고, 누르면 엉뚱한 표지가 눌리던 문제).
// 중요한 순서: 지금 도착한 곳 → 해방된 곳 → 갈 수 있는 잠긴 곳 → 아직 못 가는 곳, 같으면 화면 가운데에 가까운 것.
function hideOverlappingMarkers(width, height) {
  const shown = siteMarkers.filter((marker) => marker.kind === "landmark" && marker.box);
  if (shown.length < 2) return;
  const rank = (el) => (el.classList.contains("in-range") ? 0 : el.classList.contains("restored") ? 1 : el.classList.contains("unreachable") ? 3 : 2);
  const cx = width / 2, cy = height / 2;
  shown.forEach((marker) => {
    const el = marker.element;
    const key = el.innerHTML.length + el.className.replace(/\bhidden\b/g, "");
    if (!marker.size || marker.sizeKey !== key) {
      const w = el.offsetWidth, h = el.offsetHeight;
      if (!w || !h) { marker.rect = null; return; }   // 숨겨진 상태(미니게임 중 등)에서는 재지 않아요
      marker.size = [w, h]; marker.sizeKey = key;
    }
    const [w, h] = marker.size, { point, dx, dy } = marker.box;
    marker.rect = { l: point.x + dx * w + (dx === -1 ? -10 : 0), t: point.y - h + dy, w, h };
  });
  shown.sort((a, b) => rank(a.element) - rank(b.element) || Math.hypot(a.box.point.x - cx, a.box.point.y - cy) - Math.hypot(b.box.point.x - cx, b.box.point.y - cy));
  const placed = [];
  shown.forEach((marker) => {
    const r = marker.rect;
    if (!r) return;
    const hit = placed.some((q) => r.l < q.l + q.w - 4 && q.l < r.l + r.w - 4 && r.t < q.t + q.h - 4 && q.t < r.t + r.h - 4);
    if (hit) marker.element.classList.add("hidden");
    else placed.push(r);
  });
}

// ---------------------------------------------------------------------------
// 이동 · 걷기 · 투어
// ---------------------------------------------------------------------------
function goToPlace(place, duration = 2600) {
  if (!place) return;
  stopTour();
  stopOrbit();
  currentPlace = place;
  currentMode = "overview";
  setActiveMode("overview");
  setActivePlace(place.id);
  walkHud.classList.remove("visible");
  document.body.classList.toggle("detail-view", place.id !== overviewPlace.id);
  statusText.textContent = `${place.name} 이동 중`;

  const chapter = chapterByPlace.get(place.id);
  if (chapter && chapter.id !== activeChapterId) setActiveChapter(chapter.id, { fly: false });

  map.flyTo({
    center: place.center,
    zoom: place.zoom,
    pitch: place.pitch,
    bearing: place.bearing,
    duration,
    essential: true,
    curve: 1.42,
  });
  map.once("moveend", () => {
    if (document.body.classList.contains("game-active")) updateGameStatus();
    else statusText.textContent = place.name;
  });
}

function setActiveChapter(chapterId, { fly = true } = {}) {
  if (!chapterById.has(chapterId)) return;
  activeChapterId = chapterId;
  save.chapter = chapterId;
  window.IncheonSound?.setScene(chapterId);
  persist();
  renderMissionUI();
  if (fly && mapReady) goToPlace(placeById.get(chapterById.get(chapterId).place));
  playChapterPrologue();
}

function enterWalkMode() {
  stopTour();
  currentMode = "walk";
  if (currentPlace.walkable === false) {
    currentPlace = placeById.get(getActiveChapter().place);
    if (currentPlace.walkable === false) currentPlace = places.find((place) => place.walkable !== false);
  }
  setActiveMode("walk");
  setActivePlace(currentPlace.id);
  walkPlace.textContent = currentPlace.name;
  walkHud.classList.add("visible");
  document.body.classList.add("detail-view");
  statusText.textContent = "걷기 모드";
  map.easeTo({
    center: currentPlace.center,
    zoom: Math.max(currentPlace.zoom, 17.2),
    pitch: 78,
    bearing: currentPlace.bearing,
    duration: 1900,
    essential: true,
  });
}

function setActivePlace(id) {
  document.querySelectorAll(".place-button").forEach((button) => {
    button.classList.toggle("active", button.dataset.place === id);
  });
}

function setActiveMode(mode) {
  document.querySelectorAll(".mode").forEach((button) => {
    button.classList.toggle("active", button.dataset.mode === mode);
  });
}

function updateReadout() {
  const center = map.getCenter();
  const bearing = ((map.getBearing() % 360) + 360) % 360;
  coordinates.innerHTML = `${center.lng.toFixed(4)} E&nbsp;&nbsp;${center.lat.toFixed(4)} N`;
  zoomValue.textContent = `Z ${map.getZoom().toFixed(1)}`;
  bearingValue.textContent = `${Math.round(bearing)}° ${bearingToCardinal(bearing)}`;
}

function bearingToCardinal(bearing) {
  return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(bearing / 45) % 8];
}

function moveWalkCamera() {
  if (currentMode !== "walk" || pressedKeys.size === 0 || map.isEasing()) {
    requestAnimationFrame(moveWalkCamera);
    return;
  }

  let bearing = map.getBearing();
  const rotationSpeed = 1.25;
  if (pressedKeys.has("a")) bearing -= rotationSpeed;
  if (pressedKeys.has("d")) bearing += rotationSpeed;

  let direction = 0;
  if (pressedKeys.has("w")) direction += 1;
  if (pressedKeys.has("s")) direction -= 1;

  const center = map.getCenter();
  if (direction !== 0) {
    const metersPerFrame = 2.2 * direction;
    const rad = bearing * Math.PI / 180;
    const dLat = (Math.cos(rad) * metersPerFrame) / 111320;
    const dLng = (Math.sin(rad) * metersPerFrame) / (111320 * Math.cos(center.lat * Math.PI / 180));
    map.jumpTo({ center: [center.lng + dLng, center.lat + dLat], bearing });
  } else if (bearing !== map.getBearing()) {
    map.jumpTo({ bearing });
  }

  requestAnimationFrame(moveWalkCamera);
}

function runTour() {
  if (tourRunning) {
    stopTour();
    return;
  }
  tourRunning = true;
  currentMode = "overview";
  setActiveMode("overview");
  walkHud.classList.remove("visible");
  tourButton.classList.add("running");
  tourButton.innerHTML = '<span class="play-icon">■</span> 투어 멈추기';

  let index = 0;
  const next = () => {
    if (!tourRunning) return;
    const place = tourRoute[index % tourRoute.length];
    currentPlace = place;
    setActivePlace(place.id);
    document.body.classList.toggle("detail-view", place.id !== overviewPlace.id);
    statusText.textContent = `시네마 투어 · ${place.name}`;
    map.flyTo({
      center: place.center,
      zoom: place.zoom,
      pitch: place.pitch,
      bearing: place.bearing + (index % 2 ? 10 : -8),
      duration: 4300,
      curve: 1.25,
      essential: true,
    });
    index += 1;
    tourTimer = setTimeout(next, 5300);
  };
  next();
}

function stopTour() {
  if (!tourRunning) return;
  tourRunning = false;
  clearTimeout(tourTimer);
  map.stop();
  tourButton.classList.remove("running");
  tourButton.innerHTML = '<span class="play-icon">▶</span> 인천 시네마 투어';
  if (document.body.classList.contains("game-active")) updateGameStatus();   // 상태 글이 '시네마 투어 · …'로 남지 않게
}

// ---------------------------------------------------------------------------
// 미션 패널
// ---------------------------------------------------------------------------
function startGameExperience(moveToChapter = true) {
  gameIntro.classList.add("closed");
  document.body.classList.add("game-active");
  window.IncheonSound?.setScene(activeChapterId);
  window.setTimeout(checkAchievements, 6000);
  if (gameMode === "field") startFieldTracking();
  renderMissionUI();
  renderFieldHud();
  positionSiteMarkers();
  // 처음 시작할 때는 three.js 여는 장면(restore-cinematic.js) 뒤에 미추의 첫 대사가 이어집니다.
  const firstLaunch = Boolean(story.intro?.length) && !save.storySeen.includes(`${gameMode}:intro`);
  const introLines = arrivedByTrain ? story.arrived || story.intro : story.intro;   // 전철에서 이미 이야기를 나눴으면 짧은 인사만
  // '먼저 지도를 둘러볼게요'(moveToChapter=false)로 들어오면 첫 미션을 저절로 열지 않아요.
  const playIntro = () => playStory("intro", introLines, () => recoverMissedEndings(() => playChapterPrologue({ firstLaunch: firstLaunch && moveToChapter })));
  // 3D 오프닝 동안 뒤에서 지도 비행과 건물 로딩이 동시에 시작되지 않게 해요.
  const enter = () => {
    playIntro();
    if (!moveToChapter) return;
    const launch = () => goToPlace(placeById.get(getActiveChapter().place), 2800);
    if (mapReady) launch();
    else map.once("load", launch);
  };
  if (firstLaunch && !openingPreviewed && !arrivedByTrain) playOpeningCinematic(enter);   // 전철에서 안개와 색 이야기를 이미 봤으면 바로 지도로
  else enter();
}

// 지역 마지막 미션을 맞힌 뒤 마무리 이야기(불씨)가 나오기 전에 창을 닫았거나 폰이 꺼졌다면,
// 다음에 들어올 때 그 지역의 색 복원 장면·불씨 이야기를 이어서 보여 줘요(불씨·배지는 이 이야기를 봐야 생겨요).
function recoverMissedEndings(onDone) {
  const seen = (key) => save.storySeen.includes(`${gameMode}:${key}`);
  const missed = chapters.filter((chapter) => story.chapters?.[chapter.id]?.epilogue?.length && isChapterComplete(chapter.id) && !seen(`epilogue:${chapter.id}`));
  const allDone = toPercent(getProgress(missions)) === 100;
  const finaleMissed = allDone && story.finale?.length && !seen("finale");
  if (!missed.length && !finaleMissed) { onDone?.(); return; }
  const steps = [];
  missed.forEach((chapter) => {
    steps.push((next) => playRestoreCinematic(chapter.id, next));
    steps.push((next) => playStory(`epilogue:${chapter.id}`, story.chapters[chapter.id].epilogue, next));
    steps.push((next) => {
      const embers = save.storySeen.filter((key) => key.startsWith(`${gameMode}:epilogue:`)).length;
      if (allDone && embers === chapters.length) { next(); return; }
      playStory(`interlude:${embers}`, story.interludes?.[embers], next);
    });
  });
  if (finaleMissed) {
    steps.push((next) => playFinaleCinematic(next));
    steps.push((next) => playStory("finale", story.finale, next));
    steps.push((next) => openLetter(next));
  }
  setSequenceBusy(true);
  runSequence(steps, () => {
    setSequenceBusy(false);
    renderMissionUI();
    checkAchievements();
    onDone?.();
  });
}

function getMissionGroups(chapter) {
  const chapterMissions = getChapterMissions(chapter.id);
  const groups = [{
    id: "area",
    label: `${chapter.name} 지역 미션`,
    missions: chapterMissions.filter((mission) => !mission.landmark),
  }];
  getChapterLandmarks(chapter.id).forEach((landmark, index) => {
    groups.push({
      id: landmark.id,
      label: `랜드마크 ${index + 1} · ${landmark.name}`,
      missions: chapterMissions.filter((mission) => mission.landmark === landmark.id),
    });
  });
  return groups.filter((group) => group.missions.length > 0);
}

function describeNextMission(mission) {
  if (mission.landmark) {
    const landmark = landmarkById.get(mission.landmark);
    const required = getLandmarkRequired(landmark.id);
    const step = required.indexOf(mission) + 1;
    return {
      label: `${landmark.name} 미션 ${step}/${required.length} 시작`,
      icon: step === required.length ? "✦" : "→",
    };
  }
  const chapter = chapterById.get(mission.chapter);
  const area = getAreaMissions(chapter.id);
  return { label: `${chapter.name} 미션 ${area.indexOf(mission) + 1} 시작`, icon: "→" };
}

function renderMissionUI() {
  const chapter = getActiveChapter();
  const chapterProgress = getProgress(getChapterMissions(chapter.id));
  const totalProgress = getProgress(missions);
  const percent = toPercent(totalProgress);
  const nextMission = getNextRequiredMission(chapter.id);

  missionEyebrow.textContent = chapter.theme;
  missionTitle.textContent = chapter.title;
  missionCount.textContent = `${chapterProgress.complete}/${chapterProgress.total}`;
  missionCount.title = `${chapter.name} 필수 미션 ${chapterProgress.complete}/${chapterProgress.total} · 보너스 ${chapterProgress.bonusComplete}/${chapterProgress.bonusTotal}`;
  restorePercent.textContent = `${percent}%`;
  restoreMeterFill.style.width = `${percent}%`;

  chapterTabs.innerHTML = chapters.map((item) => {
    const complete = isChapterComplete(item.id);
    return `
      <button class="chapter-tab ${item.id === chapter.id ? "active" : ""} ${complete ? "complete" : ""}"
        data-chapter="${item.id}" type="button">
        ${item.name}${complete ? " ✓" : ""}
      </button>
    `;
  }).join("");

  // 미션 목록 위의 보기 버튼: 전체 / 🎮 놀이(미니게임) / 📜 사건 속으로
  const chapterMissions = getChapterMissions(chapter.id);
  const gameList = chapterMissions.filter((m) => m.levels?.[1]?.type && m.levels[1].type !== "event");
  const eventList = chapterMissions.filter((m) => m.event);
  const filterBar = `<div class="mission-filter" role="tablist">
      <button type="button" data-mission-filter="all" class="${missionFilter === "all" ? "on" : ""}">전체</button>
      <button type="button" data-mission-filter="games" class="${missionFilter === "games" ? "on" : ""}">🎮 놀이 <small>${countComplete(gameList)}/${gameList.length}</small></button>
      ${eventList.length ? `<button type="button" data-mission-filter="events" class="${missionFilter === "events" ? "on" : ""}">📜 사건 <small>${countComplete(eventList)}/${eventList.length}</small></button>` : ""}
    </div>`;
  if (missionFilter === "events" && !eventList.length) missionFilter = "all";
  if (missionFilter !== "all") {
    const list = missionFilter === "games" ? gameList : eventList;
    missionList.innerHTML = filterBar + `<div class="game-grid">${list.map((m) => {
      const index = missions.indexOf(m); const complete = isMissionComplete(m.id); const unlocked = isMissionUnlocked(m);
      const kind = m.event ? { icon: "📜", name: `${m.event.year} 사건 속으로` } : (GAME_KINDS[m.levels[1].type] || { icon: "🎮", name: "미니게임" });
      const needList = (m.requires || []).map((id) => missionById.get(id)).filter((x) => x && !isMissionComplete(x.id));
      const need = needList.length > 2 ? `관련 미션 ${needList.length}개를 더` : needList.map((x) => `'${x.title}'`).join(", ") + " 미션을";   // 길게 늘어놓지 않게
      return `<button class="game-tile mission-item ${complete ? "complete" : ""}" data-mission="${index}" type="button" ${unlocked ? "" : "disabled"}>
        <span class="game-icon">${complete ? "✓" : unlocked ? kind.icon : "🔒"}</span>
        <b>${escapeHtml(m.title)}</b><small>${kind.name}</small>
        <em>${complete ? "다시 하기" : unlocked ? "지금 할 수 있어요" : `${escapeHtml(need)} 풀면 열려요`}</em>
      </button>`;
    }).join("")}</div>`;
  } else missionList.innerHTML = filterBar + getMissionGroups(chapter).map((group) => {
    const required = group.missions.filter((mission) => mission.required);
    const groupComplete = countComplete(required);
    const items = group.missions.map((mission, groupIndex) => {
      const index = missions.indexOf(mission);
      const complete = isMissionComplete(mission.id);
      const unlocked = isMissionUnlocked(mission);
      const active = mission === nextMission;
      const missionLabel = mission.required ? String(groupIndex + 1).padStart(2, "0") : "★";
      const here = canPlayMissionHere(mission);
      const stateLabel = complete ? "완료" : !unlocked ? "🔒" : !here ? "가야 열림" : mission.required ? "→" : "보너스";
      return `
        <button class="mission-item ${mission.landmark ? "landmark" : ""} ${mission.required ? "required" : "bonus"} ${complete ? "complete" : ""} ${active ? "active" : ""} ${isAnniversary(mission) ? "anniv" : ""}"
          data-mission="${index}" type="button" ${unlocked ? "" : "disabled"}>
          <span class="mission-number">${complete ? "✓" : missionLabel}</span>
          <span class="mission-name"><b>${isAnniversary(mission) ? "🎉 " : ""}${mission.title}</b><small>${isAnniversary(mission) ? "오늘의 역사 · " : ""}${mission.subtitle}</small></span>
          <span class="mission-state">${stateLabel}</span>
        </button>
      `;
    }).join("");
    return `
      <section class="mission-group ${required.length > 0 && groupComplete === required.length ? "complete" : ""}">
        <div class="mission-group-head">
          <span>${group.label}</span>
          <b>${groupComplete}/${required.length}</b>
        </div>
        ${items}
      </section>
    `;
  }).join("");

  const startLabel = startGameButton.querySelector("span");
  const startSmall = startGameButton.querySelector("small");
  const course = nextMission ? getCourseLandmarks(chapter.id) : [];
  startSmall.textContent = course.length >= 2 ? `오늘의 코스: ${course.map((id) => landmarkById.get(id).name).join(" → ")}` : "";
  if (nextMission) {
    const next = describeNextMission(nextMission);
    missionAction.innerHTML = `${next.label} <span>${next.icon}</span>`;
    startLabel.textContent = totalProgress.complete > 0 ? `${chapter.name} 탐험 이어가기` : `${chapter.name} 탐험 시작`;
  } else if (percent === 100) {
    missionAction.innerHTML = "인천의 색을 모두 되찾았어요 <span>✦</span>";
    startLabel.textContent = "복원된 인천 둘러보기";
  } else {
    missionAction.innerHTML = "다음 지역 고르기 <span>↗</span>";
    startLabel.textContent = "다음 지역 탐험하기";
  }

  requestAnimationFrame(() => {
    missionList.querySelector(".mission-item.active")?.scrollIntoView({ block: "nearest" });
  });
  renderLevelUI();
  renderSiteMarkers();
  renderAlbumButton();
  updateGameStatus();
}

function updateGameStatus() {
  if (!mapReady) return;
  const chapter = getActiveChapter();
  const percent = toPercent(getProgress(getChapterMissions(chapter.id)));
  statusText.textContent = percent === 100 ? `${chapter.name} 복원 완료` : `${chapter.name} 복원 ${percent}%`;
}

// ---------------------------------------------------------------------------
// 퀴즈
// ---------------------------------------------------------------------------
function shuffle(list) {
  const result = [...list];
  for (let index = result.length - 1; index > 0; index -= 1) {
    const swap = Math.floor(Math.random() * (index + 1));
    [result[index], result[swap]] = [result[swap], result[index]];
  }
  return result;
}

function pickVariant(mission, level) {
  for (const candidate of [level, 2, 1, 3]) {
    if (mission.levels?.[candidate]) return { variant: mission.levels[candidate], level: candidate };
  }
  return null;
}

function openMission(index) {
  if (sequenceBusy || storyState) return;   // 연출·이야기가 이어지는 중이에요
  const mission = missions[index];
  if (!mission || !isMissionUnlocked(mission)) return;
  endMapPick();
  const picked = pickVariant(mission, getEffectiveLevel());
  if (!picked) return;
  if (!canPlayMissionHere(mission)) {
    showFieldLocked(mission);
    return;
  }

  // 그 시대 사람을 만나는 장면(story.encounters)이 있으면 퀴즈 앞에 한 번 보여 줍니다.
  const encounter = story.encounters?.[mission.id];
  if (Array.isArray(encounter) && encounter.length > 0 && !storyState && !save.storySeen.includes(`${gameMode}:meet:${mission.id}`)) {
    // 옛날로 가는 만남이면 짧은 '시간의 문'(restore-cinematic.js)을 지나서 만납니다.
    playTimePortal(mission.id, () => playStory(`meet:${mission.id}`, encounter, () => openMission(index)));
    return;
  }

  const chapter = chapterById.get(mission.chapter);
  const landmark = mission.landmark ? landmarkById.get(mission.landmark) : null;
  if (chapter.id !== activeChapterId) setActiveChapter(chapter.id, { fly: false });

  quizState = {
    index,
    level: picked.level,
    variant: picked.variant,
    // 정답은 항상 answers[0] 이므로 화면에 낼 때 순서를 섞습니다.
    order: picked.variant.type ? [] : shuffle(picked.variant.answers.map((_, answerIndex) => answerIndex)),
    wrong: 0,
    solved: false,
    afterClose: null,
  };

  quizCard.classList.remove("success");
  closeQuizButton.hidden = false;
  const required = landmark ? getLandmarkRequired(landmark.id) : [];
  const stepLabel = landmark
    ? mission.required
      ? `${landmark.name} 미션 ${required.indexOf(mission) + 1}/${required.length}`
      : `${landmark.name} 보너스 미션`
    : mission.required
      ? `${chapter.name} 미션 ${getAreaMissions(chapter.id).indexOf(mission) + 1}`
      : `${chapter.name} 보너스 미션`;
  quizStep.innerHTML = `${escapeHtml(stepLabel)} <em class="quiz-level">난이도 ${LEVELS[picked.level].name}</em>`;
  quizIcon.textContent = mission.icon;
  quizTitle.textContent = picked.variant.question;
  const scene = story.scenes?.[mission.id];
  window.IncheonSound?.ambience(scene ? `${scene.when || ""} ${scene.text || ""}` : null);
  quizVideo.pause();
  if (scene?.video && !window.matchMedia?.("(prefers-reduced-motion: reduce)").matches) {
    quizArt.hidden = true; quizVideo.poster = scene.image || "";
    if (quizVideo.getAttribute("src") !== scene.video) quizVideo.src = scene.video;
    quizVideo.currentTime = 0; quizVideo.hidden = false; quizVideo.play().catch(() => {});
  } else { quizVideo.hidden = true; showArt(quizArt, scene?.image || ""); }
  quizArt.style.objectPosition = scene?.focus || "";
  quizEra.hidden = !scene?.when;
  quizEra.textContent = scene?.when || "";
  // 장면 글 아래에 그 자리에 있던 사람의 한마디(scene.say = [누가, 말])를 덧붙입니다.
  const sceneSay = Array.isArray(scene?.say) ? `<br /><b>${escapeHtml(fillStory(scene.say[0]))}</b> “${escapeHtml(fillStory(scene.say[1]))}”` : "";
  quizStory.innerHTML = escapeHtml(fillStory(scene?.text || mission.story)) + sceneSay;
  const variantAnswer = picked.variant.type ? JSON.stringify({ ...picked.variant, question: "" }) : picked.variant.answers?.[0];
  quizState.words = findGlossary(picked.variant.question || "", { avoid: variantAnswer });
  quizWords.innerHTML = glossaryHtml(quizState.words);
  quizWords.hidden = !quizState.words.length;
  quizFeedback.textContent = "";
  quizFeedback.classList.remove("ok");
  document.querySelectorAll(".quiz-go-on").forEach((b) => b.remove());
  quizExplain.hidden = true;
  quizExplain.textContent = "";
  quizSource.textContent = mission.source || "";
  if (picked.variant.type) {
    renderMiniGame(picked.variant);
  } else {
    answerOptions.innerHTML = quizState.order.map((answerIndex, position) => `
      <button class="answer-button" data-answer="${answerIndex}" type="button">
        <span>${String.fromCharCode(65 + position)}</span>${picked.variant.answers[answerIndex]}
      </button>
    `).join("");
  }
  quizModal.hidden = false;

  if (!mapReady) return;
  if (landmark) {
    currentPlace = placeById.get(chapter.place);
    currentMode = `landmark-${landmark.id}-locked`;
    setActivePlace(currentPlace.id);
    document.body.classList.add("detail-view");
    const camera = landmark.lockedCamera || landmark.camera || {};
    map.flyTo({
      center: camera.center || landmark.center,
      zoom: camera.zoom ?? 16.6,
      pitch: camera.pitch ?? 65,
      bearing: camera.bearing ?? 0,
      duration: 1800,
      essential: true,
    });
    statusText.textContent = isLandmarkRestored(landmark.id) ? `${landmark.name} 복원 완료` : `${landmark.name} 기억 찾는 중`;
  } else if (currentPlace.id !== chapter.place) {
    goToPlace(placeById.get(chapter.place), 1500);
  }
}

function handleMissionAnswer(answerIndex, button) {
  if (!quizState || quizState.solved) return;
  const mission = missions[quizState.index];

  if (answerIndex !== 0) {
    sfx("wrong");
    quizState.wrong += 1;
    // 오답 노트에 적어 둡니다 (퀴즈 미션만)
    save.wrongNotes ||= {};
    const note = save.wrongNotes[mission.id] || { n: 0 };
    save.wrongNotes[mission.id] = { n: note.n + 1, level: quizState.level, at: Date.now() };
    persist();
    button.disabled = true;
    button.classList.add("wrong");
    // 색만으로 알리지 않도록 A·B·C 자리에 ✗ / ✓ 표시를 넣어요.
    const wrongMark = button.querySelector(":scope > span");
    if (wrongMark) wrongMark.textContent = "✗";
    button.setAttribute("aria-label", `틀렸어요: ${button.textContent.trim().replace(/^✗\s*/, "")}`);
    quizFeedback.classList.remove("ok");
    quizFeedback.textContent = quizState.variant.hint;
    showFeedback();   // 폰에서는 힌트가 보기 아래 화면 밖에 있어요 — 보이게 내려 줘요
    return;
  }

  button.classList.add("correct");
  const rightMark = button.querySelector(":scope > span");
  if (rightMark) rightMark.textContent = "✓";
  button.setAttribute("aria-label", `정답: ${button.textContent.trim().replace(/^✓\s*/, "")}`);
  finishMission();
}

// 퀴즈와 미니게임이 함께 쓰는 '미션 성공' 처리입니다.
function finishMission({ message } = {}) {
  if (!quizState || quizState.solved) return;
  const mission = missions[quizState.index];
  quizState.solved = true;
  answerStreak = quizState.wrong ? 0 : answerStreak + 1;
  sfx("mission", { streak: answerStreak });
  answerOptions.querySelectorAll("button").forEach((answerButton) => {
    answerButton.disabled = true;
  });

  const landmark = mission.landmark ? landmarkById.get(mission.landmark) : null;
  const cardBefore = landmark ? getCardState(landmark) : null;
  const wasLandmarkRestored = landmark ? isLandmarkRestored(landmark.id) : false;
  const wasChapterComplete = isChapterComplete(mission.chapter);
  const isNewCompletion = !isMissionComplete(mission.id);
  let levelChange = null;

  // 다시 풀 때도 한 번에 맞히면 '한 번에 정답' 별을 얻을 수 있습니다.
  // 도전 난이도(학년보다 한 단계 위, 가장 높은 건 '심화')에서 한 번에 맞히면 save.gold 에 적어요. 별 3개·골드 카드로 이어져요.
  if (quizState.wrong === 0 && quizState.level >= getChallengeLevel() && mission.required && !(save.gold ||= []).includes(mission.id)) {
    save.gold.push(mission.id);
    persist();
  }
  // 오답 노트에 있던 미션을 한 번에 맞히면 '기억 회복'
  if (quizState.wrong === 0 && save.wrongNotes?.[mission.id] && !quizState.variant.type) {
    delete save.wrongNotes[mission.id];
    save.recovered = (save.recovered || 0) + 1;
    persist();
    window.setTimeout(() => showToast("기억 회복!", "오답 노트에서 한 문제를 지웠어요", { duration: 2600 }), 1200);
  }
  if (quizState.wrong === 0 && !save.perfect.includes(mission.id)) {
    save.perfect.push(mission.id);
    persist();
  }
  if (isNewCompletion) {
    completedMissionIds.add(mission.id);
    save.history.push({ id: mission.id, mode: gameMode, level: quizState.level, wrong: quizState.wrong, at: Date.now() });
    save.history = save.history.slice(-300);
    levelChange = adaptLevel(quizState.wrong);
    persist();
  }

  const landmarkUnlocked = Boolean(landmark && !wasLandmarkRestored && isLandmarkRestored(landmark.id));
  const chapterFinished = !wasChapterComplete && isChapterComplete(mission.chapter);

  quizFeedback.textContent = message ? message : landmarkUnlocked
    ? `정답입니다! ${landmark.name}의 기억 조각이 모두 모여 봉인이 해제됩니다.`
    : !isNewCompletion
      ? "정답입니다! 이미 복원한 기억을 다시 확인했어요."
      : mission.required
        ? "정답입니다! 기억 조각을 하나 되찾았어요."
        : "정답입니다! 보너스 탐험 배지를 획득했습니다.";
  quizFeedback.classList.add("ok");
  if (mission.explain) {
    const explainWords = findGlossary(mission.explain, { skip: quizState.words || [], max: 3 });
    quizExplain.innerHTML = `<b>알아두기</b>${mission.explain}${explainWords.length ? `<span class="quiz-words">${glossaryHtml(explainWords)}</span>` : ""}`;
    quizExplain.hidden = false;
    revealExplain();
  }
  // '계속' 단추는 정답 알림·알아두기 아래에 — 설명을 읽고 나서 누르게
  const goOn = document.createElement("button");
  goOn.type = "button"; goOn.dataset.continue = ""; goOn.className = "answer-button continue quiz-go-on"; goOn.textContent = `${landmarkUnlocked ? `해방된 ${landmark.name} 보러 가기` : "계속 탐험하기"} →`;
  goOn.addEventListener("click", () => closeQuiz());
  (quizExplain.hidden ? quizFeedback : quizExplain).after(goOn);
  if (quizExplain.hidden) showFeedback();

  if (isNewCompletion) {
    window.dispatchEvent(new CustomEvent("incheon-go:progress"));
    renderMissionUI();
    syncLandmarkStates({ reveal: landmarkUnlocked ? landmark.id : null });
    updateRestorationMask();
    showRestorationToast(mission, { landmarkUnlocked });
  }

  const areaJustRestored = isNewCompletion && !mission.landmark && mission.required && isAreaRestored(mission.chapter);
  const everythingFinished = chapterFinished && toPercent(getProgress(missions)) === 100;
  const chapterStory = story.chapters?.[mission.chapter] || {};
  const cardAfter = landmark ? getCardState(landmark) : null;
  const cardEarned = Boolean(cardAfter?.owned && !cardBefore?.owned);
  const goldEarned = Boolean(cardAfter?.gold && !cardBefore?.gold);
  const rainbowEarned = Boolean(cardAfter?.rainbow && !cardBefore?.rainbow);
  const cardUpgraded = !goldEarned && !rainbowEarned && Boolean(cardAfter?.owned && cardBefore.owned && cardAfter.stars > cardBefore.stars);
  renderAlbumButton();

  const sequence = [];
  // 순서: 방금 푼 문제의 짧은 해설(학습이 바로 이어지게) → 색이 차오르는 쇼케이스 → 그 자리에서 미추의 감탄 → 3D 카드·카드 받기 → 지역 이야기
  if (isNewCompletion && story.after?.[mission.id]) sequence.push((next) => playStory(`after:${mission.id}`, story.after[mission.id], next));
  if (cardEarned) sequence.push((next) => playCinematic("playLandmarkShowcase", landmark.id, next));
  if (landmarkUnlocked) sequence.push((next) => playStory(`landmark:${landmark.id}`, story.landmarks?.[landmark.id], next));
  if (goldEarned || rainbowEarned) sequence.push((next) => playCinematic("playCardUpgrade", { id: landmark.id, tier: rainbowEarned ? "rainbow" : "gold" }, next));
  if (cardEarned || goldEarned || rainbowEarned) sequence.push((next) => showCardEarned(landmark.id, next, { gold: goldEarned, rainbow: rainbowEarned }));
  if (areaJustRestored) sequence.push((next) => playStory(`area:${mission.chapter}`, chapterStory.areaDone, next));
  // 인물 이야기: 이 지역에서 n번째로 되살린 랜드마크면 n화
  if (landmarkUnlocked) sequence.push((next) => {
    const n = getChapterLandmarks(mission.chapter).filter((l) => isLandmarkRestored(l.id)).length;
    const episode = story.episodes?.[mission.chapter]?.[n - 1];
    playStory(`episode:${mission.chapter}:${n}`, episode?.lines, next);
  });
  // 유물: 카드 다음에 "새 유물 획득!" 팝업(3D 로 돌려 보기)을 띄우고, 닫으면 유물 이야기를 들려줍니다.
  // 유물은 카드처럼 두 모드가 함께 써요 — 카드를 처음 얻을 때만 줘요(다른 모드에서 또 끝내도 '새 유물'이 다시 뜨지 않게).
  if (landmarkUnlocked && cardEarned) sequence.push((next) => {
    const art = (window.INCHEON_GO_ARTIFACTS || []).find((x) => x.landmark === landmark.id);
    if (!art) { next(); return; }
    const tell = () => playStory(`artifact:${art.id}`, story.artifacts?.[art.id], next);
    if (!window.INCHEON_GO_ARTIFACT_VIEWER) {
      showToast(`🏺 유물을 얻었어요: ${art.name}`, "앨범 > 유물 진열장에서 3D 로 돌려 볼 수 있어요", { duration: 3800 });
      tell();
      return;
    }
    sfx("card");
    window.dispatchEvent(new CustomEvent("incheon-go:artifact-view", { detail: { id: art.id, earned: true, then: tell } }));
  });
  // 걸어 보기 초대: 안을 걸어 볼 수 있는 랜드마크면 미추가 같이 들어가 보자고 해요. 이야기가 다 끝나면 카드를 열어 바로 걸어 볼 수 있게.
  const walkInvite = landmarkUnlocked && landmark.walk ? landmark : null;
  if (walkInvite) sequence.push((next) => playStory(`walk:${landmark.id}`, walkInviteLines(landmark), next));
  // 카드 세트: 이번 카드로 세트를 다 모았으면 "세트 완성!" 팝업 → 칭호 → 미추의 이야기
  const doneSet = cardEarned ? setByLandmark.get(landmark.id) : null;
  if (doneSet && getSetProgress(doneSet).done) {
    // 칭호는 팝업에서 알려 주므로, 그 전에 '새 칭호' 알림이 먼저 뜨지 않게 미리 적어 둡니다.
    save.badges ||= [];
    if (!save.badges.includes(`set-${doneSet.id}`)) { save.badges.push(`set-${doneSet.id}`); persist(); }
    sequence.push((next) => showSetComplete(doneSet, next));
  }
  // 색 복원 장면(restore-cinematic.js): 처음 지역을 끝냈을 때 불씨 이야기 바로 앞에서 한 번
  if (chapterFinished && !save.storySeen.includes(`${gameMode}:epilogue:${mission.chapter}`)) sequence.push((next) => playRestoreCinematic(mission.chapter, next));
  if (chapterFinished) sequence.push((next) => playStory(`epilogue:${mission.chapter}`, chapterStory.epilogue, next));
  // 불씨를 n개 모았을 때의 막간 이야기 (다섯 개째는 finale)
  if (chapterFinished && !everythingFinished) sequence.push((next) => {
    const embers = save.storySeen.filter((key) => key.startsWith(`${gameMode}:epilogue:`)).length;
    playStory(`interlude:${embers}`, story.interludes?.[embers], next);
  });
  // 등불의 계보: 이번에 새로 조건이 맞은 연결 이야기를 차례로 들려줍니다.
  sequence.push((next) => playBridges(next));
  // 오늘의 코스 3곳을 다 되살렸으면, 다른 장면이 다 끝난 뒤 미추가 한 번 알려 줘요(저장하지 않는 대사라 일지에는 남지 않아요).
  if (landmarkUnlocked && !everythingFinished && todayCourse && !todayCourse.done && todayCourse.ids.every(isLandmarkRestored)) {
    todayCourse.done = true;
    const names = todayCourse.ids.map((id) => landmarkById.get(id)?.name).filter(Boolean).join(", ");
    sequence.push((next) => playStory("course", [
      ["happy", `{name}, 오늘의 코스를 다 돌았어! ${names}의 기억이 돌아왔어.`],
      ["normal", "여기서 쉬어 가도 좋아. 다음에 오면 내가 이어서 안내할게. 더 하고 싶으면 계속 가자!"],
    ], next, { replay: true }));
  }
  // 마지막 장면(three.js): 다섯 불씨가 모여 인천 전체에 색이 번지는 장면을 마지막 이야기 앞에 한 번
  if (everythingFinished && !save.storySeen.includes(`${gameMode}:finale`)) sequence.push((next) => playFinaleCinematic(next));
  if (everythingFinished) sequence.push((next) => playStory("finale", story.finale, next));
  if (everythingFinished) sequence.push((next) => openLetter(next));

  quizState.afterClose = () => {
    if (levelChange) showLevelChangeToast(levelChange);
    else if (cardUpgraded) {
      showToast(`${landmark.name} 카드가 더 빛나요`, `별 ${cardAfter.stars}개 · ${cardAfter.tier === "silver" ? "실버 카드가 됐어요! " : ""}카드 도감에서 확인해 보세요`, { landmark: true, duration: 3200 });
      renderAlbumButton({ bump: true });
    }
    if (landmarkUnlocked) {
      pendingLandmarkCelebration = landmark.id;
      window.setTimeout(() => sfx("unlock"), 600);
      focusLandmark(landmark.id);
    }
    if (sequence.length === 0) return;
    // 랜드마크 등장 연출을 먼저 보여 준 뒤 이야기와 카드 획득을 잇습니다.
    // 기다리는 동안과 연출이 끝날 때까지는 다음 미션을 못 열게 막아요(연출이 새 퀴즈 위에 겹치지 않게)
    setSequenceBusy(true);
    window.setTimeout(() => {
      runSequence(sequence, () => {
        setSequenceBusy(false);
        if (chapterFinished) showChapterVictory(mission.chapter);
        else if (walkInvite) showLandmarkCard(walkInvite.id);
      });
    }, landmarkUnlocked ? 2900 : 500);
  };
}

function closeQuiz() {
  document.querySelectorAll(".quiz-go-on").forEach((b) => b.remove());
  window.setTimeout(checkAchievements, 3500);
  endMapPick();
  if (pickMarkers.length) window.setTimeout(clearPickMarkers, 2500);
  quizModal.hidden = true;
  quizVideo.pause();
  window.IncheonSound?.ambience(null);
  const afterClose = quizState?.afterClose;
  quizState = null;
  afterClose?.();
}

// 받침 유무에 따라 조사를 고릅니다. 예) josa("송도", "이", "가") → "송도가"
function josa(word, withFinal, withoutFinal) {
  const code = word.charCodeAt(word.length - 1) - 0xac00;
  if (code < 0 || code > 11171) return `${word}${withFinal}(${withoutFinal})`;
  return `${word}${code % 28 ? withFinal : withoutFinal}`;
}

// 정답 뒤 연출(쇼케이스·3D 카드·카드 받는 창·이야기)이 이어지는 동안 알림은 줄을 서서 기다렸다가 하나씩 떠요
// (골드 카드 같은 깜짝 보상을 미리 알려 버리거나 연출 위에 겹치지 않게). now: true 면 바로 띄워요.
const toastBusy = () => sequenceBusy || !!document.querySelector(".restore-cine, .card3d-overlay.show") || (!albumModal.hidden && albumModal.classList.contains("earned-mode"));
const toastLine = [];
let toastShownAt = 0, toastShownDur = 0;
const toastFresh = () => restoreToast.classList.contains("visible") && Date.now() - toastShownAt < toastShownDur - 300;
let toastWait = 0;
function showToast(title, detail, opts = {}) {
  if (opts.now || (!toastLine.length && !toastBusy() && !toastFresh())) { opts.sound && sfx(opts.sound); showToastNow(title, detail, opts); return; }
  if (toastLine.length < 6) toastLine.push([title, detail, opts, Date.now()]);
  if (!toastWait) toastWait = window.setInterval(drainToasts, 500);
}
function drainToasts() {
  if (!toastLine.length) { window.clearInterval(toastWait); toastWait = 0; return; }
  const [title, detail, opts, at] = toastLine[0];
  if (toastBusy() && Date.now() - at < 120000) return;
  if (toastFresh()) return;   // 앞 알림을 다 읽을 시간
  toastLine.shift();
  opts.sound && sfx(opts.sound); showToastNow(title, detail, opts);
}
function showToastNow(title, detail, { landmark = false, duration = 2600 } = {}) {
  window.clearTimeout(toastTimer); toastShownAt = Date.now(); toastShownDur = duration;
  restoreToast.classList.toggle("landmark", landmark);
  restoreToastTitle.textContent = title;
  restoreToastDetail.textContent = detail;
  restoreToast.classList.add("visible");
  toastTimer = window.setTimeout(() => restoreToast.classList.remove("visible"), duration);
}

function showRestorationToast(mission, { landmarkUnlocked = false } = {}) {
  const chapter = chapterById.get(mission.chapter);
  const landmark = mission.landmark ? landmarkById.get(mission.landmark) : null;
  const areaJustRestored = !mission.landmark && mission.required && isAreaRestored(chapter.id);
  let title = "기억 조각을 발견했습니다";
  let detail = `${chapter.name}의 기억이 복원되고 있어요`;

  if (landmarkUnlocked) {
    title = `${landmark.name} 봉인 해제`;
    detail = `${josa(landmark.name, "이", "가")} 제 모습과 색을 되찾고 있어요`;
  } else if (!mission.required) {
    title = "보너스 배지 획득";
    detail = `${landmark ? landmark.name : chapter.name} 탐험 기록이 완성됐어요`;
  } else if (areaJustRestored) {
    title = `${chapter.name} 지역 미션 완료`;
    detail = getChapterLandmarks(chapter.id).length > 0
      ? "이제 랜드마크 미션을 풀 수 있어요"
      : `${josa(chapter.name, "이", "가")} 색을 되찾았어요`;
  } else if (landmark) {
    const required = getLandmarkRequired(landmark.id);
    detail = `${landmark.name}의 봉인 조각을 ${countComplete(required)}/${required.length} 복구했어요`;
  }

  showToast(title, detail, { landmark: landmarkUnlocked, now: true });
  colorMapElement.classList.remove("restoration-pulse");
  void colorMapElement.offsetWidth;
  colorMapElement.classList.add("restoration-pulse");
}

function showLevelChangeToast(change) {
  const level = LEVELS[getEffectiveLevel()];
  renderLevelUI();
  if (change === "up") showToast("탐험 레벨 UP", `실력이 쑥쑥! 이제 '${level.name}' 문제에 도전해요`, { duration: 3400 });
  else showToast("문제를 조금 바꿨어요", `차근차근 풀 수 있게 '${level.name}' 문제로 이어갈게요`, { duration: 3400 });
}

function showChapterVictory(chapterId) {
  const chapter = chapterById.get(chapterId);
  const progress = getProgress(getChapterMissions(chapterId));
  const allDone = toPercent(getProgress(missions)) === 100;
  const chapterIds = new Set(getChapterMissions(chapterId).map((mission) => mission.id));
  const records = save.history.filter((record) => chapterIds.has(record.id) && (record.mode || "map") === gameMode);
  const firstTry = records.filter((record) => record.wrong === 0).length;
  const landmarkNames = getChapterLandmarks(chapterId).map((landmark) => landmark.name).join(" · ");

  quizState = null; clearQuizMedia();
  quizCard.classList.add("success");
  closeQuizButton.hidden = false;
  quizStep.textContent = `${chapter.name} 복원 완료`;
  quizIcon.textContent = "✦";
  quizTitle.textContent = allDone ? "인천의 색을 모두 되찾았습니다!" : `${josa(chapter.name, "이", "가")} 색을 되찾았습니다!`;
  quizStory.textContent = allDone
    ? "송도에서 강화도까지, 인천 곳곳의 기억이 모두 돌아왔습니다. 여러분이 되찾은 이야기를 친구와 가족에게도 들려주세요."
    : `${chapter.theme}. ${landmarkNames ? `${landmarkNames}의 기억이 돌아왔습니다. ` : ""}다른 지역에서도 색을 잃은 기억이 여러분을 기다리고 있어요.`;
  quizFeedback.textContent = `필수 미션 ${progress.complete}/${progress.total} · 보너스 ${progress.bonusComplete}/${progress.bonusTotal} · 한 번에 맞힌 문제 ${firstTry}개`;
  quizFeedback.classList.add("ok");
  quizExplain.hidden = true;
  quizEra.hidden = true;
  quizSource.textContent = "INCHEON GO!";
  answerOptions.innerHTML = `<button class="answer-button correct" data-close-victory type="button">${allDone ? "복원된 인천 둘러보기" : "다음 지역 고르기"} →</button>`;
  quizModal.hidden = false;
}

// ---------------------------------------------------------------------------
// 랜드마크 보기 · 해방 연출
// ---------------------------------------------------------------------------
function updateLandmarkRevealPosition() {
  if (!mapReady || !landmarkRevealActive) return;
  const point = map.project(landmarkRevealCenter);
  landmarkRevealFx.style.setProperty("--fx-x", `${point.x}px`);
  landmarkRevealFx.style.setProperty("--fx-y", `${point.y}px`);
}

function playLandmarkRevealEffect(center) {
  window.clearTimeout(landmarkRevealTimer);
  landmarkRevealCenter = center;
  landmarkRevealActive = true;
  updateLandmarkRevealPosition();
  landmarkRevealFx.classList.remove("play");
  void landmarkRevealFx.offsetWidth;
  landmarkRevealFx.classList.add("play");
  landmarkRevealTimer = window.setTimeout(() => {
    landmarkRevealFx.classList.remove("play");
    landmarkRevealActive = false;
  }, 3200);
}

// 랜드마크 둘레를 한 바퀴 도는 카메라. 지도를 만지면 바로 멈춥니다.
let orbitToken = 0;

function stopOrbit() {
  orbitToken += 1;
}

function orbitLandmark(landmark, { turns = 3 } = {}) {
  if (!mapReady) return;
  const token = ++orbitToken;
  let remaining = turns;
  const step = () => {
    if (token !== orbitToken || remaining <= 0) return;
    remaining -= 1;
    map.easeTo({
      center: landmark.center,
      bearing: map.getBearing() + 120,
      duration: 4200,
      easing: (t) => t,
      essential: true,
    });
    map.once("moveend", step);
  };
  step();
}

// 걸어 보기 초대 대사: 처음 알려 줄 때는 어떻게 걷는지까지, 그다음부터는 한마디로.
function hasWalkedAnywhere() {
  return save.storySeen.some((key) => key.startsWith(`${gameMode}:walk:`))
    || landmarks.some((l) => l.walk && (window.IncheonWalk?.found(l.id) ?? 0) > 0);
}
function walkInviteLines(landmark) {
  const total = landmark.walk.fragments.length;
  if (hasWalkedAnywhere()) {
    if (landmark.walk.ride) return [["happy", `${landmark.name}에 직접 타 볼 수 있어! 기억 조각 ${total}개가 숨어 있대. 같이 타러 가자!`]];
    return [["happy", `${landmark.name}도 안으로 들어가 걸어 볼 수 있어! 기억 조각 ${total}개가 숨어 있대. 같이 찾으러 가자!`]];
  }
  return [
    ["happy", `{name}, 잠깐! 이제 ${landmark.name} 안으로 직접 들어가 볼 수 있어!`],
    ["normal", "나랑 같이 걸어 다니는 거야. 가고 싶은 곳을 콕 누르면 내가 그리로 걸어갈게."],
    ["happy", `곳곳에 반짝이는 기억 조각 ${total}개가 숨어 있대. 다 찾으면 그곳의 옛이야기가 하나씩 돌아와!`],
  ];
}
// 이미 되살린 곳 중에 걸어 볼 수 있는 곳이 있는데 한 번도 걸어 보지 않았다면, 미추가 한 번 알려 줘요.
function nudgeWalk() {
  if (storyState || hasWalkedAnywhere()) return;
  const open = landmarks.filter((l) => l.walk && isLandmarkRestored(l.id));
  if (!open.length) return;
  const pick = open.find((l) => l.chapter === activeChapterId) || open[0];
  playStory(`walk:${pick.id}`, [
    ["happy", `{name}, 좋은 소식! 우리가 되살린 ${pick.name} 안으로 이제 직접 들어가 걸어 볼 수 있어.`],
    ["normal", "지도에서 🚶 표시가 붙은 곳을 눌러 봐. 같이 걸으며 숨은 기억 조각을 찾자!"],
  ]);
}

// 해방된 랜드마크의 정보 카드
function showLandmarkCard(id) {
  const landmark = landmarkById.get(id);
  if (!landmark) return;
  const bonus = missions.find(
    (mission) => mission.landmark === id && !mission.required && !isMissionComplete(mission.id) && isMissionUnlocked(mission)
  );
  quizState = null; clearQuizMedia();
  quizCard.classList.add("success");
  closeQuizButton.hidden = false;
  quizStep.textContent = "되찾은 랜드마크";
  quizIcon.textContent = "✦";
  quizTitle.textContent = landmark.name;
  quizEra.hidden = true;
  quizStory.textContent = landmark.caption || "";
  quizFeedback.textContent = "";
  quizSource.textContent = "";
  const facts = landmark.facts || [];
  quizExplain.hidden = facts.length === 0;
  quizExplain.innerHTML = `<b>되찾은 기억</b>${facts.map((fact) => `· ${fact}`).join("<br>")}`;
  const walkFound = window.IncheonWalk?.found(id) ?? 0;
  const walkTotal = landmark.walk?.fragments.length ?? 0;
  const walkFirst = walkTotal > 0 && walkFound < walkTotal;
  const orbitButton = `<button class="answer-button${walkFirst ? "" : " continue"}" data-orbit="${id}" type="button">한 바퀴 둘러보기 ↻</button>`;
  const walkButton = walkTotal
    ? `<button class="answer-button${walkFirst ? " continue" : ""}" data-walk="${id}" type="button">${landmark.walk.ride ? `${landmark.walk.rideIcon || "🚝"} ${walkFound ? "이어서" : "미추와"} ${landmark.walk.ride} 타 보기` : `🚶 ${walkFound ? "이어서 걸어 보기" : "미추와 안으로 걸어 보기"}`} · 기억 조각 ${walkFound}/${walkTotal}${walkFound >= walkTotal ? " ✓" : ""}</button>`
    : "";
  // 아트홀(hall-3d.js): 아트센터 인천 콘서트홀 안에서 친구들과 선생님이 고른 영상·그림을 함께 감상해요.
  const hallButton = id === "art-center" ? `<button class="answer-button" data-hall="1" type="button">🎵 아트홀 들어가기 · 함께 감상</button>` : "";
  answerOptions.innerHTML = `
    ${walkFirst ? walkButton + orbitButton : orbitButton + walkButton}
    ${hallButton}
    <button class="answer-button" data-transit="${id}" type="button">🚇 대중교통으로 가는 길 · 가까운 역과 버스</button>
    ${bonus ? `<button class="answer-button" data-mission-open="${missions.indexOf(bonus)}" type="button"><span>★</span>보너스 미션 · ${bonus.title}</button>` : ""}
  `;
  quizModal.hidden = false;
}

function orbitAfterMove(id) {
  const landmark = landmarkById.get(id);
  if (landmark && mapReady) map.once("moveend", () => orbitLandmark(landmark, { turns: 3 }));
}

function focusLandmark(id) {
  const landmark = landmarkById.get(id);
  if (!landmark || !mapReady) return;
  if (!isLandmarkRestored(id)) {
    const next = getNextLandmarkMission(id) || getNextRequiredMission(landmark.chapter);
    if (next) openMission(missions.indexOf(next));
    return;
  }
  const shouldCelebrate = pendingLandmarkCelebration === id;
  pendingLandmarkCelebration = null;
  if (landmark.chapter !== activeChapterId) setActiveChapter(landmark.chapter, { fly: false });
  map.stop();
  currentPlace = placeById.get(chapterById.get(landmark.chapter).place);
  currentMode = `landmark-${id}`;
  setActiveMode("overview");
  setActivePlace(currentPlace.id);
  walkHud.classList.remove("visible");
  document.body.classList.add("detail-view");
  const camera = landmark.camera || {};
  map.flyTo({
    center: camera.center || landmark.center,
    zoom: camera.zoom ?? 17,
    pitch: camera.pitch ?? 62,
    bearing: camera.bearing ?? 0,
    duration: 2800,
    curve: 1.25,
    essential: true,
  });
  stopOrbit();
  if (shouldCelebrate) {
    playLandmarkRevealEffect(landmark.center);
    // 등장 연출이 끝나면 건물 둘레를 천천히 한 바퀴 돕니다.
    map.once("moveend", () => orbitLandmark(landmark));
  }
  statusText.textContent = `${landmark.name} 복원 완료`;
}

// 정답 뒤 '알아두기'가 화면 아래로 밀려 있으면 부드럽게 내려서 보여 줍니다(노트북·태블릿 가로 화면에서 그냥 지나치지 않게).
function showFeedback() {
  setTimeout(() => {
    const el = document.querySelector(".quiz-go-on") || quizFeedback;
    if (el.getBoundingClientRect().bottom <= window.innerHeight - 8) return;
    el.scrollIntoView({ block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }, 80);
}
function revealExplain() {
  setTimeout(() => {   // '계속' 단추까지 다 붙은 뒤에 재요
    if (quizExplain.hidden) return;
    const target = document.querySelector(".quiz-go-on") || quizExplain;   // 알아두기 아래 '계속' 단추까지 보이게
    const r = target.getBoundingClientRect();
    if (r.bottom <= window.innerHeight - 8) return;
    target.scrollIntoView({ block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    // 부드럽게 내려가지 못한 경우(느린 기기·가려진 탭)에는 바로 맞춰요
    setTimeout(() => { if (target.isConnected && target.getBoundingClientRect().bottom > window.innerHeight - 8) target.scrollIntoView({ block: "nearest" }); }, 700);
  }, 120);
}

function resetGameProgress() {
  // 지금 하고 있는 모드의 진행 상황만 지웁니다.
  // '한 번에 정답'·'도전 난이도' 기록도 이 모드에서만 푼 미션은 지워요(다시 얻은 카드가 곧바로 골드로 나오지 않게).
  const otherMode = completedByMode[gameMode === "map" ? "field" : "map"];
  const keepIfOther = (id) => !completedMissionIds.has(id) || otherMode.has(id);
  save.perfect = (save.perfect || []).filter(keepIfOther);
  save.gold = (save.gold || []).filter(keepIfOther);
  completedMissionIds.clear();
  save.history = save.history.filter((record) => (record.mode || "map") !== gameMode);
  save.storySeen = save.storySeen.filter((key) => !key.startsWith(`${gameMode}:`));
  save.player.level = save.player.baseLevel;
  save.player.recent = [];
  persist();
  renderMissionUI();
  syncLandmarkStates();
  updateRestorationMask();
  if (mapReady) goToPlace(placeById.get(getActiveChapter().place), 1500);
}

// ---------------------------------------------------------------------------
// 색 복원 마스크: 컬러 지도를 챕터별 원 모양으로 오려 무채색 지도 위에 보여 줍니다.
// ---------------------------------------------------------------------------
function syncColorMap(force = false) {
  if (!mapReady || !colorMapReady) return;
  if (colorCover === "none" && force !== true && map.isMoving()) return;   // 화면에 되찾은 곳이 하나도 없으면 색 지도는 보이지 않으니 끄는 동안 따라 그리지 않아요(멈추면 맞춰요)
  if (document.body.classList.contains("transit-live") || document.body.classList.contains("transit-riding")) return; // 색 지도가 가려진 동안에는 따라 그리지 않아요(끝나면 돌아오는 카메라가 다시 맞춰요)
  colorMap.jumpTo({
    center: map.getCenter(),
    zoom: map.getZoom(),
    pitch: map.getPitch(),
    bearing: map.getBearing(),
  });
}

const shownRadius = {};
let radiusAnimating = false;
// 색 지도가 화면을 얼마나 덮는지: full 다 덮음(회색 지도와 안개는 안 보여요) · part 일부 · none 하나도 안 보임. 안 보이는 쪽은 map-perf.js 가 쉬게 해요
let colorCover = "part";
function setColorCover(v) {
  if (colorCover === v) return; const was = colorCover; colorCover = v; colorMapElement.dataset.cover = v; if (was === "none") syncColorMap(true);
  window.dispatchEvent(new CustomEvent("incheon-go:map-cover", { detail: v }));
}

function getTargetRadius(chapter) {
  const radii = chapter.radii || [0];
  return radii[Math.min(getAreaCompletedCount(chapter.id), radii.length - 1)] || 0;
}

function drawRestorationMask() {
  // 지금 보고 있는 지역의 지역 미션을 모두 풀었다면 화면 전체를 색으로 채웁니다.
  const viewChapter = chapterByPlace.get(currentPlace.id);
  if (viewChapter && isAreaRestored(viewChapter.id)) {
    colorMapElement.dataset.clip = colorMapElement.style.clipPath = "inset(0)"; setColorCover("full");
    return;
  }
  const circles = [], W = map.getContainer().clientWidth, H = map.getContainer().clientHeight; let any = false, all = false;
  chapters.forEach((chapter) => {
    const radius = shownRadius[chapter.id] || 0;
    if (radius <= 0) return;
    const center = map.project(chapter.center);
    const edge = map.project([chapter.center[0] + radius, chapter.center[1]]);
    const pixels = Math.hypot(edge.x - center.x, edge.y - center.y);
    if (pixels < 0.5) return;
    const y = center.y.toFixed(1);
    const r = pixels.toFixed(1);
    const nx = Math.max(0, Math.min(W, center.x)) - center.x, ny = Math.max(0, Math.min(H, center.y)) - center.y; if (Math.hypot(nx, ny) >= pixels) return;   // 화면에 걸치지 않는 동그라미
    any = true; if (Math.hypot(Math.max(Math.abs(center.x), Math.abs(W - center.x)), Math.max(Math.abs(center.y), Math.abs(H - center.y))) <= pixels - 1) all = true;
    circles.push(`M ${(center.x - pixels).toFixed(1)} ${y} a ${r} ${r} 0 1 0 ${(pixels * 2).toFixed(1)} 0 a ${r} ${r} 0 1 0 ${(-pixels * 2).toFixed(1)} 0 Z`);
  });
  const clip = all ? "inset(0)" : circles.length > 0
    ? `path("${circles.join(" ")}")`
    : "circle(0px at 50% 50%)"; if (colorMapElement.dataset.clip !== clip) { colorMapElement.dataset.clip = clip; colorMapElement.style.clipPath = clip; }
  setColorCover(all ? "full" : any ? "part" : "none");
}

function stepRestorationMask() {
  let moving = false;
  chapters.forEach((chapter) => {
    const target = getTargetRadius(chapter);
    const current = shownRadius[chapter.id] ?? target;
    const gap = target - current;
    const next = Math.abs(gap) < Math.max(target, current) * 0.004 + 1e-6 ? target : current + gap * 0.075;
    if (next !== target) moving = true;
    shownRadius[chapter.id] = next;
  });
  drawRestorationMask();
  if (moving) requestAnimationFrame(stepRestorationMask);
  else radiusAnimating = false;
}

function updateRestorationMask() {
  if (!mapReady || radiusAnimating) return;
  radiusAnimating = true;
  stepRestorationMask();
}

// ---------------------------------------------------------------------------
// 이벤트
// ---------------------------------------------------------------------------
placeNav.addEventListener("click", (event) => {
  const button = event.target.closest(".place-button");
  if (!button) return;
  goToPlace(placeById.get(button.dataset.place));
});

$(".brand").addEventListener("click", (event) => {
  event.preventDefault();
  goToPlace(overviewPlace);
});

document.querySelectorAll(".mode").forEach((button) => {
  button.addEventListener("click", () => {
    if (button.dataset.mode === "walk") enterWalkMode();
    else goToPlace(currentPlace, 1400);
  });
});

tourButton.addEventListener("click", runTour);
gradeOptions.addEventListener("click", (event) => {
  const button = event.target.closest(".grade-button");
  if (!button) return;
  setGrade(button.dataset.grade);
  // 고른 뒤에는 시작 단추가 보이게 내려 줘요(작은 폰에서는 화면 아래에 숨어 있어요)
  window.setTimeout(() => { const r = startGameButton.getBoundingClientRect(); if (r.bottom > window.innerHeight - 8) startGameButton.scrollIntoView({ block: "nearest", behavior: "smooth" }); }, 60);
});
// 첫 인트로 "인천행 전철"(arrival.js): 이 기기에 처음 온 대원은 이름·학년·모습을 미추와 이야기하며 정해요.
let arrivedByTrain = false;
const heardStory = () => save.storySeen.some((key) => !String(key).startsWith("anniv:"));   // '오늘의 역사' 알림은 이야기를 들은 것으로 치지 않아요
const isFirstVisit = () => !profiles.list.some((profile) => profile.name) && !hasAnyProgress() && !save.player.grade && !heardStory();
const showClassicSetup = () => { gameIntro.classList.remove("first"); renderExplorerUI(); renderGradeOptions(); renderModeUI(); };
gameIntro.classList.toggle("first", isFirstVisit());
const openEditor = () => import("./avatar-editor.js?v=20270101-w455").then((m) => m.openAvatarEditor({ colorIdx: 5 }));
const playArrival = (extra = {}) => import("./arrival.js?v=20270101-w457").then((m) => m.play({
  name: getCurrentProfile().name || "",
  grade: save.player.grade,
  grades: GRADES.filter((grade) => !grade.hidden).map(({ id, label }) => ({ id, label })),
  mode: gameMode,
  avatar: () => { try { return Boolean(JSON.parse(localStorage.getItem(`incheongo.hall.profile${profiles.current === "p1" ? "" : `:${profiles.current}`}`))?.a); } catch { return false; } },
  portrait: (mood) => story.portrait?.(mood) || "",
  setName: (name) => {
    const met = profiles.list.find((profile) => profile.name === name);
    explorerNameInput.value = name; commitExplorerName();
    return { returning: Boolean(met) && (hasAnyProgress() || heardStory()) };
  },
  setGrade, setMode: setGameMode, editor: openEditor,
  ...extra,
}));
$("#skip-arrival").addEventListener("click", () => { showClassicSetup(); explorerNameInput.focus({ preventScroll: true }); });
const rideIn = (extra) => async (event) => {
  const button = event.currentTarget; if (button.disabled) return; button.disabled = true;
  let result = null;
  try { result = await playArrival(extra); } catch (error) { console.warn("첫 인트로를 열지 못했어요.", error); }
  button.disabled = false; showClassicSetup();
  if (!result?.done || !save.player.grade) return;   // 건너뛰면 지금까지 정한 것만 채운 준비 칸으로
  arrivedByTrain = !result.returning;
  const course = getCourseLandmarks(getActiveChapter().id);
  todayCourse = course.length >= 2 ? { ids: course, done: false } : null;
  startGameExperience(true);
};
$("#start-arrival").addEventListener("click", rideIn());
$("#new-arrival").addEventListener("click", rideIn({ name: "", grade: null }));   // 여럿이 쓰는 기기: 새로 온 친구는 이름부터
startGameButton.addEventListener("click", () => {
  if (!save.player.grade) {   // 학년을 먼저 골라요
    gradeOptions.classList.remove("nudge"); void gradeOptions.offsetWidth; gradeOptions.classList.add("nudge");
    gradeOptions.scrollIntoView({ block: "nearest", behavior: "smooth" });
    showToast("먼저 학년을 골라 주세요", "학년에 맞는 문제가 나와요", { duration: 2200, now: true });
    return;
  }
  commitExplorerName();
  const course = getCourseLandmarks(getActiveChapter().id);
  todayCourse = course.length >= 2 ? { ids: course, done: false } : null;
  startGameExperience(true);
});
exploreOnlyButton.addEventListener("click", () => {
  commitExplorerName();
  startGameExperience(false);
});

document.querySelectorAll("[data-game-mode]").forEach((button) => {
  button.addEventListener("click", () => setGameMode(button.dataset.gameMode));
});
modeSwitchButton.addEventListener("click", () => setGameMode(gameMode === "field" ? "map" : "field"));
fieldLocateButton.addEventListener("click", () => {
  if (!fieldPosition) return;
  stopTour();
  map.flyTo({ center: fieldPosition.center, zoom: Math.max(map.getZoom(), 16.5), duration: 1600, essential: true });
});
if (FIELD_TEST) {
  map.on("click", (event) => {
    if (gameMode !== "field") return;
    fieldPosition = { center: [event.lngLat.lng, event.lngLat.lat], accuracy: 5 };
    fieldError = null;
    onFieldPositionChange();
  });
}

chapterTabs.addEventListener("click", (event) => {
  const button = event.target.closest(".chapter-tab");
  if (button) setActiveChapter(button.dataset.chapter);
});
missionToggle.addEventListener("click", () => {
  const collapsed = missionPanel.classList.toggle("collapsed");
  missionToggle.setAttribute("aria-expanded", String(!collapsed));
  missionToggle.textContent = collapsed ? "▲ 미션 · 🎮 놀이 목록 펼치기" : "접기";
});
missionAction.addEventListener("click", () => {
  if (sequenceBusy) return;   // 정답 뒤 연출이 끝난 다음에 눌러요
  const next = getNextRequiredMission(activeChapterId);
  if (next) {
    openMission(missions.indexOf(next));
    return;
  }
  const unfinished = chapters.find((chapter) => !isChapterComplete(chapter.id));
  if (unfinished) showToast("다음 지역을 골라 보세요", "지도 위의 표지나 위쪽 지역 버튼을 눌러요", { duration: 3200 });
  goToPlace(overviewPlace);
});
missionList.addEventListener("click", (event) => {
  const filter = event.target.closest("[data-mission-filter]");
  if (filter) { missionFilter = filter.dataset.missionFilter; sfx("page"); renderMissionUI(); return; }
  const button = event.target.closest(".mission-item");
  if (!button || button.disabled) return;
  openMission(Number(button.dataset.mission));
});
levelSelect.addEventListener("change", () => {
  const value = levelSelect.value;
  save.player.mode = value === "auto" ? "auto" : Number(value);
  persist();
  renderLevelUI();
});
answerOptions.addEventListener("click", (event) => {
  const button = event.target.closest(".answer-button");
  if (!button) return;
  if (handleMiniGameClick(button)) return;
  if (button.dataset.closeVictory !== undefined) {
    quizModal.hidden = true;
    goToPlace(overviewPlace);
    return;
  }
  if (button.dataset.continue !== undefined) {
    closeQuiz();
    return;
  }
  if (button.dataset.orbit) {
    quizModal.hidden = true;
    orbitLandmark(landmarkById.get(button.dataset.orbit));
    return;
  }
  if (button.dataset.transit) {
    // 노선도(transit.js): 이 랜드마크 가까운 전철역과 지나는 버스를 보여 줘요.
    quizModal.hidden = true;
    window.IncheonTransit?.openFor?.(button.dataset.transit);
    return;
  }
  if (button.dataset.walk) {
    // 걸어 보기(walk-3d.js): 랜드마크 안을 미추와 걸으며 기억 조각을 찾아요.
    quizModal.hidden = true;
    window.dispatchEvent(new CustomEvent("incheon-go:walk", { detail: { id: button.dataset.walk } }));
    return;
  }
  if (button.dataset.hall) {
    quizModal.hidden = true;
    window.dispatchEvent(new CustomEvent("incheon-go:hall", { detail: {} }));
    return;
  }
  if (button.dataset.missionOpen) {
    openMission(Number(button.dataset.missionOpen));
    return;
  }
  if (button.dataset.switchMap !== undefined) {
    quizModal.hidden = true;
    setGameMode("map");
    openMission(Number(button.dataset.switchMap));
    return;
  }
  if (button.dataset.fieldGoto) {
    quizModal.hidden = true;
    stopTour();
    map.flyTo({ center: button.dataset.fieldGoto.split(",").map(Number), zoom: 15.5, pitch: 55, duration: 2200, essential: true });
    return;
  }
  if (button.dataset.answer === undefined || button.disabled) return;
  handleMissionAnswer(Number(button.dataset.answer), button);
});
closeQuizButton.addEventListener("click", closeQuiz);
storyBox.addEventListener("click", () => advanceStory());
storySkipButton.addEventListener("click", (event) => {
  event.stopPropagation();
  advanceStory({ skip: true });
});
quizModal.addEventListener("click", (event) => {
  if (event.target === quizModal) closeQuiz();
});
siteMarkerLayer.addEventListener("click", (event) => {
  const button = event.target.closest(".site-marker");
  if (!button) return;
  if (button.dataset.chapter) {
    setActiveChapter(button.dataset.chapter);
    return;
  }
  const wasRestored = isLandmarkRestored(button.dataset.landmark);
  focusLandmark(button.dataset.landmark);
  if (wasRestored) showLandmarkCard(button.dataset.landmark);
});

albumButton.addEventListener("click", openAlbum);
$("#album-close").addEventListener("click", closeAlbum);
// 큰 카드를 기울여 보는 효과
albumModal.addEventListener("pointermove", (event) => {
  const flip = event.target.closest?.("[data-flip]");
  if (!flip || event.pointerType === "touch") return;
  const rect = flip.getBoundingClientRect();
  const x = (event.clientX - rect.left) / rect.width - 0.5;
  const y = (event.clientY - rect.top) / rect.height - 0.5;
  flip.style.setProperty("--tilt-x", `${(-y * 12).toFixed(2)}deg`);
  flip.style.setProperty("--tilt-y", `${(x * 14).toFixed(2)}deg`);
  flip.style.setProperty("--glare-x", `${((x + 0.5) * 100).toFixed(1)}%`);
  flip.style.setProperty("--glare-y", `${((y + 0.5) * 100).toFixed(1)}%`);
});
albumModal.addEventListener("pointerout", (event) => {
  const flip = event.target.closest?.("[data-flip]");
  if (!flip || flip.contains(event.relatedTarget)) return;
  flip.style.setProperty("--tilt-x", "0deg");
  flip.style.setProperty("--tilt-y", "0deg");
});
albumModal.addEventListener("keydown", (event) => {
  const flip = event.target.closest?.("[data-flip]");
  if (flip && (event.key === "Enter" || event.key === " ")) { event.preventDefault(); flip.click(); }
});
// 소리 버튼: 지금 소리 상태를 아이콘으로 보여 줍니다.
const soundButton = $("#sound-button");
function renderSoundButton() {
  const st = window.IncheonSound?.settings;
  if (!soundButton || !st) return;
  const mode = st.music && st.sfx ? "all" : st.sfx ? "sfx" : "off";
  soundButton.dataset.mode = mode;
  const quiet = (st.volume ?? 0.7) <= 0;
  soundButton.querySelector("span").textContent = quiet || mode === "off" ? "🔇" : mode === "sfx" || (st.volume ?? 0.7) < 0.35 ? "🔉" : "🔊";
  soundButton.querySelector("b").textContent = mode === "all" ? "소리" : mode === "sfx" ? "효과음만" : "소리 끔";
}
// 소리 버튼을 누르면 작은 설정 메뉴: 소리(음악+효과음 / 효과음만 / 끄기), 대사 읽어 주기 버튼(보이기 / 숨기기)
const soundMenu = document.createElement("div");
soundMenu.className = "sound-menu glass";
soundMenu.hidden = true;
soundMenu.setAttribute("role", "dialog");
soundMenu.setAttribute("aria-label", "소리 설정");
soundMenu.innerHTML = `
  <p>소리</p>
  <div class="sound-seg">
    <button type="button" data-sound="all">음악+효과음</button>
    <button type="button" data-sound="sfx">효과음만</button>
    <button type="button" data-sound="off">끄기</button>
  </div>
  <div class="sound-vols">
    <label><span>🔊 전체</span><input type="range" min="0" max="100" step="5" data-vol="master" aria-label="전체 소리 크기"><b data-vol-out="master"></b></label>
    <label><span>🎵 음악</span><input type="range" min="0" max="100" step="5" data-vol="music" aria-label="음악과 배경 소리 크기"><b data-vol-out="music"></b></label>
    <label><span>✨ 효과음</span><input type="range" min="0" max="100" step="5" data-vol="sfx" aria-label="효과음 크기"><b data-vol-out="sfx"></b></label>
    <label data-vol-voice><span>🗣️ 목소리</span><input type="range" min="0" max="100" step="5" data-vol="voice" aria-label="대사 읽어 주기 목소리 크기"><b data-vol-out="voice"></b></label>
  </div>
  <div data-voice-row>
    <p>대사 읽어 주기 버튼</p>
    <div class="sound-seg">
      <button type="button" data-voice="on">보이기</button>
      <button type="button" data-voice="off">숨기기</button>
    </div>
  </div>`;
document.body.append(soundMenu);
// 볼륨 막대 값 (0~100). 전체는 0.7 을 70 으로 그대로 보여 줘요.
function volValue(kind) {
  const st = window.IncheonSound?.settings || {};
  if (kind === "master") return Math.round((st.volume ?? 0.7) * 100);
  if (kind === "music") return Math.round((st.musicVol ?? 1) * 100);
  if (kind === "sfx") return Math.round((st.sfxVol ?? 1) * 100);
  return Math.round((window.IncheonVoice?.settings.vol ?? 1) * 100);
}
function renderVolumes() {
  soundMenu.querySelectorAll("[data-vol]").forEach((r) => { const v = volValue(r.dataset.vol); if (document.activeElement !== r) r.value = v; r.style.setProperty("--p", `${v}%`); soundMenu.querySelector(`[data-vol-out="${r.dataset.vol}"]`).textContent = v; });
  soundMenu.querySelector("[data-vol-voice]").hidden = !window.IncheonVoice?.supported;
}
soundMenu.addEventListener("input", (event) => {
  const r = event.target.closest("[data-vol]"); if (!r) return;
  const v = Number(r.value) / 100;
  if (r.dataset.vol === "voice") window.IncheonVoice?.setVolume?.(v); else window.IncheonSound?.setVolume?.(r.dataset.vol, v);
  r.style.setProperty("--p", `${r.value}%`);
  soundMenu.querySelector(`[data-vol-out="${r.dataset.vol}"]`).textContent = r.value;
});
// 막대를 놓으면 그 크기로 한 번 들려줘요
soundMenu.addEventListener("change", (event) => {
  const r = event.target.closest("[data-vol]"); if (!r) return;
  if (r.dataset.vol === "voice") window.IncheonVoice?.speak?.("이 크기로 읽어 줄게!", { who: "michu" });
  else if (r.dataset.vol !== "music") sfx("tap");
  renderSoundButton();
});
function renderSoundMenu() {
  renderVolumes();
  const mode = soundButton?.dataset.mode;
  soundMenu.querySelectorAll("[data-sound]").forEach((b) => b.classList.toggle("on", b.dataset.sound === mode));
  const voice = window.IncheonVoice;
  soundMenu.querySelector("[data-voice-row]").hidden = !voice?.supported;
  soundMenu.querySelectorAll("[data-voice]").forEach((b) => b.classList.toggle("on", (b.dataset.voice === "on") === Boolean(voice?.settings.ui)));
}
function toggleSoundMenu(open = soundMenu.hidden) {
  soundMenu.hidden = !open;
  soundButton?.setAttribute("aria-expanded", String(open));
  if (!open || !soundButton) return;
  const rect = soundButton.getBoundingClientRect();
  soundMenu.style.top = `${Math.round(rect.bottom + 8)}px`;
  soundMenu.style.right = `${Math.max(8, Math.round(window.innerWidth - rect.right))}px`;
  renderSoundMenu();
}
soundButton?.addEventListener("click", (event) => { event.stopPropagation(); toggleSoundMenu(); });
soundMenu.addEventListener("click", (event) => {
  event.stopPropagation();
  const sound = event.target.closest("[data-sound]")?.dataset.sound;
  const voice = event.target.closest("[data-voice]")?.dataset.voice;
  if (sound && window.IncheonSound) {
    window.IncheonSound.setSfx(sound !== "off");
    window.IncheonSound.setMusic(sound === "all");
    if (sound !== "off") sfx("tap");
    renderSoundButton();
  }
  if (voice) window.IncheonVoice?.setUi(voice === "on");
  renderSoundMenu();
});
document.addEventListener("click", () => { if (!soundMenu.hidden) toggleSoundMenu(false); });
document.addEventListener("keydown", (event) => { if (event.key === "Escape" && !soundMenu.hidden) toggleSoundMenu(false); });
window.addEventListener("resize", () => { if (!soundMenu.hidden) toggleSoundMenu(false); });
renderSoundButton();
albumModal.addEventListener("submit", (event) => {
  const form = event.target.closest("[data-ember-form]");
  if (!form) return;
  event.preventDefault();
  const text = form.text.value.trim();
  if (text.length < 5) { form.querySelector(".gallery-error").textContent = "들은 이야기를 조금만 더 적어 주세요."; return; }
  save.myEmber = { text: text.slice(0, 200), from: form.from.value.trim().slice(0, 12), when: (form.when?.value || "").trim().slice(0, 20), where: (form.where?.value || "").trim().slice(0, 20), at: Date.now() };
  persist();
  sfx("ember");
  const back = form.dataset.where === "letter" ? () => renderLetter() : () => renderMyEmberPage();
  // 미추가 이야기를 듣고 한마디 합니다. 이야기 상자가 도감 위에 오도록 잠깐 도감을 내려요.
  albumModal.hidden = true;
  playStory("my-ember", emberReactionLines(save.myEmber), () => { albumModal.hidden = false; back(); checkAchievements(); }, { replay: true });
});
window.addEventListener("incheon-go:field-note-saved", () => { window.setTimeout(checkAchievements, 600); });
albumTabCards.addEventListener("click", () => { sfx("tap"); renderAlbumGrid(); });
albumTabJournal.addEventListener("click", () => { sfx("page"); renderJournal(); });
$("#album-tab-notes")?.addEventListener("click", () => { sfx("page"); renderWrongNotes(); });
$("#album-tab-badges")?.addEventListener("click", () => { sfx("tap"); checkAchievements(); renderBadges(); });
$("#album-tab-events")?.addEventListener("click", () => { sfx("page"); renderEventCards(); });
$("#album-tab-artifacts")?.addEventListener("click", () => { sfx("page"); renderArtifacts(); });
albumModal.addEventListener("click", (event) => {
  if (event.target === albumModal) {
    closeAlbum();
    return;
  }
  if (event.target.closest("[data-letter]")) { sfx("page"); renderLetter(); return; }
  const review = event.target.closest("[data-review]");
  if (review) { closeAlbum(); openMission(Number(review.dataset.review)); return; }
  const wear = event.target.closest("[data-wear]");
  if (wear) { save.title = save.title === wear.dataset.wear ? "" : wear.dataset.wear; persist(); sfx("stamp"); renderBadges(); return; }
  if (event.target.closest("[data-album-back-journal]")) { renderJournal(); return; }
  const emberEdit = event.target.closest("[data-ember-edit]");
  if (emberEdit) { if (emberEdit.dataset.emberEdit === "letter") renderLetter({ edit: true }); else renderMyEmberPage({ edit: true }); return; }
  if (event.target.closest("[data-my-ember]")) { sfx("page"); renderMyEmberPage(); return; }
  if (event.target.closest("[data-ember-card]")) { sfx("tap"); downloadEmberCard(); return; }
  const journalButton = event.target.closest("[data-journal]");
  if (journalButton) {
    replayJournal(journalButton.dataset.journal);
    return;
  }
  const setChip = event.target.closest("[data-set]");
  if (setChip) { sfx("tap"); albumSetFilter = albumSetFilter === setChip.dataset.set ? "" : setChip.dataset.set; renderAlbumGrid(); return; }
  const card = event.target.closest(".album-grid .lm-card");
  if (card) {
    showCardDetail(card.dataset.card);
    return;
  }
  const flip = event.target.closest("[data-flip]");
  if (flip) {
    // 뒷면의 글을 넘겨 읽을 때는 뒤집지 않습니다.
    if (event.target.closest(".back-scroll") && flip.classList.contains("flipped")) return;
    flip.classList.toggle("flipped");
    sfx("flip");
    flip.closest(".flip-wrap")?.querySelector(".flip-hint")?.replaceChildren(flip.classList.contains("flipped") ? "↺ 카드를 눌러 앞면으로" : "↻ 카드를 눌러 뒷면을 보세요");
    return;
  }
  const button = event.target.closest("button");
  if (!button) return;
  if (button.dataset.albumBack !== undefined) renderAlbumGrid();
  else if (button.dataset.albumClose !== undefined) closeAlbum();
  else if (button.dataset.albumMission) {
    closeAlbum();
    openMission(Number(button.dataset.albumMission));
  } else if (button.dataset.albumChapter) {
    closeAlbum();
    setActiveChapter(button.dataset.albumChapter);
  } else if (button.dataset.albumVisit) {
    closeAlbum();
    focusLandmark(button.dataset.albumVisit);
    orbitAfterMove(button.dataset.albumVisit);
  }
});
explorerNameInput.addEventListener("change", commitExplorerName);
explorerNameInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") explorerNameInput.blur();
});
explorerList.addEventListener("click", (event) => {
  const chip = event.target.closest(".explorer-chip");
  if (chip) switchProfile(chip.dataset.profile);
});
// 대원을 바꾸려면 시작 화면으로 돌아갑니다.
$("#explorer-switch").addEventListener("click", () => window.location.reload());

// 실수로 진행 상황을 지우지 않도록 두 번 눌러야 초기화됩니다.
resetProgressButton.addEventListener("click", () => {
  if (!resetProgressButton.classList.contains("armed")) {
    resetProgressButton.classList.add("armed");
    resetProgressButton.dataset.armedAt = String(Date.now());
    resetProgressButton.textContent = "정말 지울까요? 지금 탐험의 미션·카드 기록이 모두 지워져요. 한 번 더 누르면 지워요";
    resetArmedTimer = window.setTimeout(() => {
      resetProgressButton.classList.remove("armed");
      resetProgressButton.textContent = "진행 초기화";
    }, 4000);
    return;
  }
  if (Date.now() - Number(resetProgressButton.dataset.armedAt || 0) < 900) return;   // 빠른 두 번 누름(더블탭 실수)으로는 지우지 않아요
  window.clearTimeout(resetArmedTimer);
  resetProgressButton.classList.remove("armed");
  resetProgressButton.textContent = "진행 초기화";
  resetGameProgress();
});

map.on("move", () => {
  updateReadout();
  syncColorMap();
  updateRestorationMask();
  updateLandmarkRevealPosition();
  positionSiteMarkers();
});
map.on("moveend", () => { updateRestorationMask(); syncColorMap(true); });
map.on("dragstart", stopTour);
map.on("wheel", stopTour);
["mousedown", "touchstart", "wheel"].forEach((type) => map.getCanvas().addEventListener(type, stopOrbit, { passive: true }));
window.addEventListener("resize", () => {
  updateRestorationMask();
  positionSiteMarkers();
});

window.addEventListener("keydown", (event) => {
  const key = event.key.toLowerCase();
  if (storyState) {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      advanceStory();
    } else if (event.key === "Escape") {
      advanceStory({ skip: true });
    }
    return;
  }
  if (event.key === "Escape" && !albumModal.hidden) {
    closeAlbum();
    return;
  }
  if (event.target === explorerNameInput) return;
  if (event.key === "Escape" && !quizModal.hidden) {
    closeQuiz();
    return;
  }
  if (["w", "a", "s", "d"].includes(key)) {
    pressedKeys.add(key);
    if (currentMode === "walk") event.preventDefault();
  }
});
window.addEventListener("keyup", (event) => pressedKeys.delete(event.key.toLowerCase()));
window.addEventListener("blur", () => pressedKeys.clear());

// 태블릿·휴대폰용 화면 버튼 (누르고 있는 동안 이동)
document.querySelectorAll("[data-walk-key]").forEach((button) => {
  const key = button.dataset.walkKey;
  const release = () => pressedKeys.delete(key);
  button.addEventListener("pointerdown", (event) => {
    event.preventDefault();
    pressedKeys.add(key);
  });
  ["pointerup", "pointerleave", "pointercancel"].forEach((type) => button.addEventListener(type, release));
  button.addEventListener("contextmenu", (event) => event.preventDefault());
});

// 좁은 화면(휴대폰)에서는 지도가 보이도록 미션 목록을 접은 채로 시작합니다.
if (window.matchMedia("(max-width: 760px)").matches) missionToggle.click();

// 시작 화면의 안내 캐릭터. 직접 넣은 이미지가 있으면 불러온 뒤 바꿔 그립니다.
const preview = $("#opening-preview");
window.addEventListener("load", () => {
  preview.hidden = !window.IncheonRestoreCinematic?.playOpening;
});
preview.addEventListener("click", async () => {
  if (preview.disabled) return;
  preview.disabled = true;
  try {
    const ride = await playArrival({ preview: true }).catch(() => null);   // 전철 이야기부터, 이어서 하늘에서 본 인천
    if (ride && !ride.done) return;
    if (await window.IncheonRestoreCinematic.playOpening({ preview: true })) openingPreviewed = true;
  } catch (error) {
    console.warn("오프닝을 재생하지 못했어요.", error);
  } finally {
    preview.disabled = false;
    preview.focus({ preventScroll: true });
  }
});
const introGuide = $("#intro-michu");
const renderIntroGuide = () => {
  if (introGuide && story.portrait) introGuide.innerHTML = story.portrait("happy");
};
renderIntroGuide();
window.addEventListener("incheon-go:guide-image", () => {
  renderIntroGuide();
  if (storyState) renderStoryLine();
});

buildSiteMarkers();
renderExplorerUI();
renderAlbumButton();
renderModeUI();
renderGradeOptions();
renderMissionUI();
requestAnimationFrame(moveWalkCamera);
// 걸어 보기를 닫으면 지도 표시의 찾은 조각 수를 새로 고쳐요.
window.addEventListener("incheon-go:walk-closed", () => renderSiteMarkers());
window.setTimeout(() => announceAnniversary(), 0);

// ---------------------------------------------------------------------------
// 미니게임 미션: 연표 잇기(order), 지도 탐정(map), 기억 카드(match)
// 미션 데이터의 levels[n].type 으로 고릅니다. 성공하면 finishMission() 으로 퀴즈와 똑같이 처리합니다.
// ---------------------------------------------------------------------------
let mapPick = null;      // 지도 탐정을 하는 동안의 상태
let pickBar = null;      // 지도 위에 뜨는 안내 막대
let pickMarkers = [];

function renderMiniGame(variant) {
  const game = { type: variant.type };
  quizState.game = game;
  if (variant.type === "order") {
    game.picked = [];
    game.items = shuffle(variant.items.map((_, i) => i));
    answerOptions.innerHTML = `
      <p class="mini-help">일어난 순서대로 하나씩 눌러 주세요. 잘못 누르면 그 카드를 다시 누르면 돼요.</p>
      ${game.items.map((i) => `
        <button class="answer-button order-item" data-order="${i}" type="button">
          <span>·</span>${escapeHtml(variant.items[i])}
        </button>`).join("")}`;
  } else if (variant.type === "match") {
    game.open = [];
    game.matched = 0;
    game.misses = 0;
    game.busy = false;
    const deck = [];
    variant.pairs.forEach(([landmarkId, clue], pair) => {
      const landmark = landmarkById.get(landmarkId);
      deck.push({ pair, html: `<img src="${cards.imageUrl(landmarkId)}" alt="" decoding="async" /><b>${escapeHtml(landmark?.name || landmarkId)}</b>` , kind: "name" });
      deck.push({ pair, html: `<em>${escapeHtml(clue)}</em>`, kind: "clue" });
    });
    game.cards = shuffle(deck);
    answerOptions.innerHTML = `
      <p class="mini-help">카드를 두 장씩 뒤집어 <b>장소</b>와 <b>설명</b>의 짝을 찾아 주세요.</p>
      <div class="match-grid cols-${game.cards.length <= 6 ? 3 : game.cards.length <= 8 ? 4 : 5}">
        ${game.cards.map((card, k) => `
          <button class="answer-button match-card ${card.kind}" data-match="${k}" type="button">
            <span class="match-back">?</span><span class="match-face">${card.html}</span>
          </button>`).join("")}
      </div>`;
  } else if (variant.type === "map") {
    game.tries = 0;
    answerOptions.innerHTML = `
      <p class="mini-help">지도로 가서 알맞은 곳을 눌러 주세요. 정답에서 약 ${formatMeters(variant.toleranceM)} 안을 누르면 성공이에요.</p>
      <button class="answer-button continue" data-pick-start type="button">지도에서 찾으러 가기 →</button>`;
  } else {
    renderMiniGame2(variant);
  }
}

function formatMeters(meters) {
  return meters >= 1000 ? `${(meters / 1000).toFixed(1).replace(/\.0$/, "")}km` : `${Math.round(meters / 10) * 10}m`;
}

function missMiniGame(extra = "") {
  sfx("wrong");
  quizState.wrong += 1;
  quizFeedback.classList.remove("ok");
  quizFeedback.textContent = [extra, quizState.variant.hint].filter(Boolean).join(" ");
}

function handleMiniGameClick(button) {
  if (!quizState?.game || quizState.solved) return false;
  if (handleMiniGame2Click(button)) return true;
  const { game, variant } = quizState;

  if (button.dataset.order !== undefined) {
    const item = Number(button.dataset.order);
    const at = game.picked.indexOf(item);
    if (at >= 0) {
      // 누른 카드를 다시 누르면 그 카드부터 뒤를 모두 되돌립니다.
      game.picked.splice(at).forEach((undo) => {
        const b = answerOptions.querySelector(`[data-order="${undo}"]`);
        b.classList.remove("picked", "wrong");
        b.querySelector("span").textContent = "·";
      });
      return true;
    }
    game.picked.push(item);
    sfx("tap");
    button.classList.add("picked");
    button.querySelector("span").textContent = String(game.picked.length);
    if (game.picked.length === variant.items.length) {
      if (game.picked.every((value, position) => value === position)) {
        answerOptions.querySelectorAll(".order-item").forEach((b) => b.classList.add("correct"));
        finishMission({ message: "정답입니다! 시간의 순서가 바로잡혔어요." });
      } else {
        const firstWrong = game.picked.findIndex((value, position) => value !== position);
        missMiniGame(`${firstWrong + 1}번째부터 순서가 달라요.`);
        game.picked.forEach((value, position) => {
          if (position >= firstWrong) answerOptions.querySelector(`[data-order="${value}"]`).classList.add("wrong");
        });
        window.setTimeout(() => {
          if (!quizState || quizState.game !== game) return;
          game.picked.splice(firstWrong).forEach((undo) => {
            const b = answerOptions.querySelector(`[data-order="${undo}"]`);
            b.classList.remove("picked", "wrong");
            b.querySelector("span").textContent = "·";
          });
        }, 900);
      }
    }
    return true;
  }

  if (button.dataset.match !== undefined) {
    if (game.busy || button.classList.contains("flipped")) return true;
    const k = Number(button.dataset.match);
    button.classList.add("flipped");
    game.open.push(k);
    if (game.open.length < 2) return true;
    const [a, b] = game.open;
    game.open = [];
    const ca = game.cards[a], cb = game.cards[b];
    const buttons = [a, b].map((i) => answerOptions.querySelector(`[data-match="${i}"]`));
    if (ca.pair === cb.pair && ca.kind !== cb.kind) {
      buttons.forEach((el) => el.classList.add("matched"));
      game.matched += 1;
      sfx("match");
      quizFeedback.classList.add("ok");
      quizFeedback.textContent = `짝을 찾았어요! (${game.matched}/${variant.pairs.length})`;
      if (game.matched === variant.pairs.length) {
        // 짝 수만큼은 틀려도 괜찮아요. 그보다 많이 틀린 만큼만 '틀림'으로 셉니다.
        quizState.wrong = Math.max(0, game.misses - variant.pairs.length);
        finishMission({ message: `모든 짝을 찾았어요! 두 장씩 ${game.misses + variant.pairs.length}번 뒤집었어요.` });
      }
    } else {
      game.misses += 1;
      game.busy = true;
      sfx("wrong");
      quizFeedback.classList.remove("ok");
      quizFeedback.textContent = "짝이 아니에요. 어디에 있었는지 기억해 두세요!";
      buttons.forEach((el) => el.classList.add("wrong"));
      window.setTimeout(() => {
        buttons.forEach((el) => el.classList.remove("flipped", "wrong"));
        game.busy = false;
      }, 950);
    }
    return true;
  }

  if (button.dataset.pickStart !== undefined) {
    startMapPick();
    return true;
  }
  return false;
}

// ── 지도 탐정 ─────────────────────────────────────────────────────────────
const COMPASS = ["북", "북동", "동", "남동", "남", "남서", "서", "북서"];
function compassFrom([lng1, lat1], [lng2, lat2]) {
  const y = Math.sin((lng2 - lng1) * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180);
  const x = Math.cos(lat1 * Math.PI / 180) * Math.sin(lat2 * Math.PI / 180)
    - Math.sin(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) * Math.cos((lng2 - lng1) * Math.PI / 180);
  const deg = (Math.atan2(y, x) * 180 / Math.PI + 360) % 360;
  return COMPASS[Math.round(deg / 45) % 8];
}

// 색 지도(color-map)가 기본 지도 위를 덮고 있어서, 표시는 지도 밖의 겹 위에 직접 그립니다.
let pickLayer = null;
function clearPickMarkers() {
  pickMarkers.forEach((marker) => marker.el.remove());
  pickMarkers = [];
}

function placePickMarkers() {
  pickMarkers.forEach(({ el, lngLat }) => {
    const p = map.project(lngLat);
    el.style.transform = `translate(${p.x}px, ${p.y}px) translate(-50%, -50%)`;
  });
}

function addPickMarker(lngLat, kind) {
  if (!pickLayer) {
    pickLayer = document.createElement("div");
    pickLayer.className = "pick-layer";
    map.getContainer().parentElement.appendChild(pickLayer);
    map.on("move", placePickMarkers);
  }
  const el = document.createElement("div");
  el.className = `pick-marker ${kind}`;
  pickLayer.appendChild(el);
  pickMarkers.push({ el, lngLat });
  placePickMarkers();
}

function startMapPick() {
  if (!quizState || quizState.solved || !mapReady) return;
  const variant = quizState.variant;
  mapPick = { state: quizState };
  quizModal.hidden = true;
  document.body.classList.add("map-pick");
  stopTour();
  clearPickMarkers();
  if (!pickBar) {
    pickBar = document.createElement("div");
    pickBar.className = "pick-bar glass";
    pickBar.innerHTML = `
      <span class="quiz-step">🗺️ 지도 탐정</span>
      <b class="pick-question"></b>
      <p class="pick-message" aria-live="polite"></p>
      <div class="pick-actions">
        <button type="button" data-pick-reopen>문제 다시 보기</button>
        <button type="button" data-pick-cancel>그만하기</button>
      </div>`;
    document.body.appendChild(pickBar);
    pickBar.addEventListener("click", (event) => {
      if (event.target.closest("[data-pick-cancel]")) closeQuiz();
      else if (event.target.closest("[data-pick-reopen]")) {
        endMapPick();
        quizModal.hidden = false;
      }
    });
  }
  pickBar.querySelector(".pick-question").textContent = variant.question;
  pickBar.querySelector(".pick-message").textContent = "지도를 움직여 찾은 뒤, 그곳을 한 번 눌러 주세요.";
  pickBar.hidden = false;
  const view = variant.view || {};
  map.flyTo({ center: view.center, zoom: view.zoom ?? 12.5, pitch: 0, bearing: 0, duration: 1600, essential: true });
}

function endMapPick() {
  mapPick = null;
  document.body.classList.remove("map-pick");
  if (pickBar) pickBar.hidden = true;
}

function handleMapPick(lngLat) {
  if (!mapPick || mapPick.state !== quizState || !quizState || quizState.solved) return;
  const variant = quizState.variant;
  const point = [lngLat.lng, lngLat.lat];
  const distance = distanceMeters(point, variant.target);
  quizState.game.tries += 1;
  if (distance <= variant.toleranceM) {
    clearPickMarkers();
    addPickMarker(variant.target, "target");
    addPickMarker(point, "hit");
    endMapPick();
    map.flyTo({ center: variant.target, zoom: Math.max(map.getZoom(), variant.view?.successZoom ?? 14.5), duration: 1200, essential: true });
    answerOptions.innerHTML = `<p class="mini-help">찾은 곳과 정답 사이 거리: 약 ${formatMeters(distance)}</p>`;
    window.setTimeout(() => {
      if (!quizState || quizState.solved) return;
      quizModal.hidden = false;
      finishMission({ message: `정답입니다! ${josa(variant.place || "그곳", "을", "를")} 찾았어요.` });
    }, 1300);
    return;
  }
  quizState.wrong += 1;
  sfx("wrong");
  clearPickMarkers();
  addPickMarker(point, "miss");
  const direction = compassFrom(point, variant.target);
  const near = distance < variant.toleranceM * 3 ? "아깝다! " : "";
  const tip = quizState.game.tries >= 2 ? ` ${variant.hint}` : "";
  pickBar.querySelector(".pick-message").textContent =
    `${near}약 ${formatMeters(distance)} 떨어져 있어요. ${direction}쪽으로 더 가 보세요.${tip}`;
}

if (typeof map !== "undefined") {
  map.on("click", (event) => {
    if (mapPick) handleMapPick(event.lngLat);
  });
}

// ---------------------------------------------------------------------------
// 미니게임 2: 분류하기(sort), O/X 스피드(ox), 그림 속 찾기(spot), 등대 불빛(beacon)
// ---------------------------------------------------------------------------
function renderMiniGame2(variant) {
  const game = quizState.game;
  if (variant.type === "sort") {
    game.queue = shuffle(variant.items.map((_, i) => i));
    game.done = 0;
    answerOptions.innerHTML = `
      <p class="mini-help">카드가 어느 쪽에 들어가는지 골라 주세요. <b class="sort-count"></b></p>
      <div class="sort-card"></div>
      <div class="sort-bins">
        ${variant.bins.map((bin, b) => `<button class="answer-button sort-bin" data-bin="${b}" type="button"><span>${b === 0 ? "◀" : "▶"}</span>${escapeHtml(bin)}</button>`).join("")}
      </div>`;
    showSortItem();
  } else if (variant.type === "ox") {
    startOxRound();
  } else if (variant.type === "spot") {
    game.found = new Set();
    answerOptions.innerHTML = `
      <p class="mini-help">그림을 눌러 아래 것들을 모두 찾아 주세요.</p>
      <div class="spot-frame" data-spot-frame>
        <img src="${variant.image}" alt="찾기 그림" draggable="false" />
      </div>
      <div class="spot-list">${variant.targets.map((t, i) => `<span class="spot-chip" data-spot-chip="${i}">${escapeHtml(t.name)}</span>`).join("")}</div>`;
    answerOptions.querySelector("[data-spot-frame]").addEventListener("click", onSpotClick);
  } else if (variant.type === "beacon") {
    startBeacon();
  } else {
    renderMiniGame3(variant);
  }
}

// ── 분류하기 ──
function showSortItem() {
  const { game, variant } = quizState;
  const item = variant.items[game.queue[0]];
  answerOptions.querySelector(".sort-card").textContent = item[0];
  answerOptions.querySelector(".sort-count").textContent = `(${game.done + 1}/${variant.items.length})`;
}

function onSortPick(bin, button) {
  const { game, variant } = quizState;
  const index = game.queue[0];
  const [text, answer, note] = variant.items[index];
  const card = answerOptions.querySelector(".sort-card");
  if (bin !== answer) {
    sfx("wrong");
    quizState.wrong += 1;
    button.classList.remove("wrong"); void button.offsetWidth; button.classList.add("wrong");
    quizFeedback.classList.remove("ok");
    quizFeedback.textContent = note ? `아니에요! ${note}` : `아니에요! ${variant.hint}`;
    return;
  }
  button.classList.remove("wrong");
  quizFeedback.classList.add("ok");
  quizFeedback.textContent = note ? `맞아요! ${note}` : "맞아요!";
  game.queue.shift();
  sfx("pick");
  game.done += 1;
  card.classList.remove("pop"); void card.offsetWidth; card.classList.add("pop");
  if (game.queue.length === 0) {
    card.textContent = "모두 나눴어요!";
    finishMission({ message: `정답입니다! ${variant.items.length}장을 모두 알맞게 나눴어요.` });
    return;
  }
  showSortItem();
}

// ── O/X 스피드 ──
function startOxRound() {
  const { game, variant } = quizState;
  game.list = shuffle(variant.statements.map((_, i) => i));
  game.at = 0;
  game.right = 0;
  game.misses = 0;
  answerOptions.innerHTML = `
    <p class="mini-help">${variant.seconds ? `한 문장에 ${variant.seconds}초! ` : ""}맞으면 O, 틀리면 X를 눌러 주세요. <b class="ox-count"></b></p>
    <div class="ox-card"><div class="ox-timer"><i></i></div><p class="ox-text"></p></div>
    <div class="ox-buttons">
      <button class="answer-button ox-btn o" data-ox="1" type="button">O</button>
      <button class="answer-button ox-btn x" data-ox="0" type="button">X</button>
    </div>`;
  showOxStatement();
}

function showOxStatement() {
  const { game, variant } = quizState;
  const s = variant.statements[game.list[game.at]];
  quizFeedback.textContent = ""; quizFeedback.classList.remove("ok", "wrong");   // 앞 문장의 해설이 새 문장 밑에 남지 않게
  answerOptions.querySelector(".ox-text").textContent = s[0];
  answerOptions.querySelector(".ox-count").textContent = `(${game.at + 1}/${game.list.length})`;
  answerOptions.querySelectorAll(".ox-btn").forEach((b) => { b.disabled = false; b.classList.remove("correct", "wrong"); });
  const bar = answerOptions.querySelector(".ox-timer i");
  window.clearTimeout(game.timer);
  if (variant.seconds) {
    bar.style.transition = "none"; bar.style.width = "100%"; void bar.offsetWidth;
    bar.style.transition = `width ${variant.seconds}s linear`; bar.style.width = "0%";
    const mine = game;
    game.timer = window.setTimeout(() => { if (quizState?.game === mine) onOxAnswer(null); }, variant.seconds * 1000);
  } else {
    bar.parentElement.hidden = true;
  }
}

function onOxAnswer(value) {
  const { game, variant } = quizState;
  window.clearTimeout(game.timer);
  const [, truth, note] = variant.statements[game.list[game.at]];
  const ok = value !== null && Boolean(value) === truth;
  answerOptions.querySelectorAll(".ox-btn").forEach((b) => {
    b.disabled = true;
    if (Number(b.dataset.ox) === (truth ? 1 : 0)) b.classList.add("correct");
    else if (value !== null && Number(b.dataset.ox) === value) b.classList.add("wrong");
  });
  if (ok) game.right += 1; else game.misses += 1;
  sfx(ok ? "pick" : "wrong");
  quizFeedback.classList.toggle("ok", ok);
  quizFeedback.textContent = `${value === null ? "시간 초과! " : ok ? "맞아요! " : "아쉬워요! "}${note || ""}`;
  const mine = game;
  window.setTimeout(() => {
    if (quizState?.game !== mine) return;
    game.at += 1;
    if (game.at < game.list.length) { showOxStatement(); return; }
    const need = game.list.length - 1;
    if (game.right >= need) {
      quizState.wrong = game.misses;
      finishMission({ message: `정답입니다! ${game.list.length}문제 중 ${game.right}문제를 맞혔어요.` });
    } else {
      quizState.wrong += 1;
      quizFeedback.classList.remove("ok");
      quizFeedback.textContent = `${game.list.length}문제 중 ${game.right}문제를 맞혔어요. ${need}문제 이상 맞혀야 해요.`;
      answerOptions.insertAdjacentHTML("beforeend", `<button class="answer-button continue" data-ox-retry type="button">다시 도전하기 ↻</button>`);
    }
  }, ok ? 900 : 1700);
}

// ── 그림 속 찾기 ──
function onSpotClick(event) {
  if (!quizState?.game || quizState.solved || quizState.game.type !== "spot") return;
  const { game, variant } = quizState;
  const frame = event.currentTarget;
  const rect = frame.getBoundingClientRect();
  const x = ((event.clientX - rect.left) / rect.width) * 100;
  const y = ((event.clientY - rect.top) / rect.height) * 100;
  const pad = 3;
  const hit = variant.targets.findIndex((t, i) => !game.found.has(i)
    && t.boxes.some(([x0, y0, x1, y1]) => x >= x0 - pad && x <= x1 + pad && y >= y0 - pad && y <= y1 + pad));
  const mark = document.createElement("span");
  mark.className = `spot-mark ${hit >= 0 ? "hit" : "miss"}`;
  mark.style.left = `${x}%`;
  mark.style.top = `${y}%`;
  frame.appendChild(mark);
  if (hit < 0) {
    sfx("wrong");
    quizState.wrong += 1;
    quizFeedback.classList.remove("ok");
    quizFeedback.textContent = quizState.wrong >= 3 ? variant.hint : "거기에는 없어요. 다시 찾아보세요!";
    window.setTimeout(() => mark.remove(), 700);
    return;
  }
  game.found.add(hit);
  sfx("pick");
  answerOptions.querySelector(`[data-spot-chip="${hit}"]`).classList.add("found");
  quizFeedback.classList.add("ok");
  quizFeedback.textContent = `${variant.targets[hit].name} 찾았다! (${game.found.size}/${variant.targets.length})`;
  if (game.found.size === variant.targets.length) {
    quizState.wrong = Math.max(0, quizState.wrong - 2);   // 두 번까지 빗나간 건 봐줍니다.
    finishMission({ message: "정답입니다! 그림 속 기억을 모두 찾았어요." });
  }
}

// ── 등대 불빛: 배를 눌러 불빛으로 길을 비춰 주세요 ──
function startBeacon() {
  const { game, variant } = quizState;
  Object.assign(game, { ships: [], saved: 0, crashed: 0, spawnAt: 0, last: 0, running: true, nextId: 0 });
  answerOptions.innerHTML = `
    <p class="mini-help">배가 바위에 닿기 전에 배를 눌러 등대 불빛을 비춰 주세요. <b class="beacon-score"></b></p>
    <div class="beacon-field" data-beacon>
      <div class="beacon-rocks"></div>
      <div class="beacon-tower"><i></i></div>
      <div class="beacon-beam"></div>
    </div>`;
  const field = answerOptions.querySelector("[data-beacon]");
  field.addEventListener("pointerdown", (event) => {
    const el = event.target.closest(".beacon-ship");
    if (!el || !game.running) return;
    const ship = game.ships.find((s) => s.id === Number(el.dataset.id));
    if (!ship || ship.state !== "sail") return;
    ship.state = "saved";
    game.saved += 1;
    sfx("beam");
    el.classList.add("saved");
    const beam = field.querySelector(".beacon-beam");
    const dx = ship.x - 12, dy = ship.y - 70;
    beam.style.width = `${Math.hypot(dx * field.clientWidth / 100, dy * field.clientHeight / 100)}px`;
    beam.style.transform = `rotate(${Math.atan2(dy * field.clientHeight / 100, dx * field.clientWidth / 100)}rad)`;
    beam.classList.remove("on"); void beam.offsetWidth; beam.classList.add("on");
    updateBeaconScore();
  });
  updateBeaconScore();
  const tick = (now) => {
    if (quizState?.game !== game || !game.running) return;
    const dt = game.last ? Math.min(0.05, (now - game.last) / 1000) : 0;
    game.last = now;
    if (now >= game.spawnAt && game.saved + game.ships.filter((s) => s.state === "sail").length < variant.goal) {
      const ship = { id: game.nextId++, x: 104, y: 18 + Math.random() * 48, state: "sail" };
      const el = document.createElement("button");
      el.type = "button";
      el.className = "beacon-ship";
      el.dataset.id = ship.id;
      el.textContent = "⛴";
      el.setAttribute("aria-label", "배");
      field.appendChild(el);
      ship.el = el;
      game.ships.push(ship);
      game.spawnAt = now + variant.gap * 1000 * (0.7 + Math.random() * 0.6);
    }
    game.ships.forEach((ship) => {
      if (ship.state === "sail") {
        ship.x -= (88 / variant.seconds) * dt;
        if (ship.x <= 22) {
          ship.state = "crash";
          game.crashed += 1;
          sfx("crash");
          ship.el.classList.add("crash");
          updateBeaconScore();
        }
      } else if (ship.state === "saved") {
        ship.y -= 30 * dt; ship.x += 6 * dt;
      }
      ship.el.style.left = `${ship.x}%`;
      ship.el.style.top = `${ship.y}%`;
    });
    game.ships = game.ships.filter((ship) => {
      if ((ship.state === "saved" && ship.y < -10) || (ship.state === "crash" && (ship.gone = (ship.gone || 0) + dt) > 1.2)) {
        ship.el.remove();
        return false;
      }
      return true;
    });
    if (game.crashed >= variant.lives) {
      game.running = false;
      quizState.wrong += 1;
      quizFeedback.classList.remove("ok");
      quizFeedback.textContent = `배 ${game.crashed}척이 바위에 부딪혔어요. ${variant.hint}`;
      answerOptions.insertAdjacentHTML("beforeend", `<button class="answer-button continue" data-beacon-retry type="button">다시 비추기 ↻</button>`);
      return;
    }
    if (game.saved >= variant.goal) {
      game.running = false;
      quizState.wrong += game.crashed;
      finishMission({ message: `정답입니다! 배 ${game.saved}척을 무사히 항구로 이끌었어요.` });
      return;
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

function updateBeaconScore() {
  const { game, variant } = quizState;
  answerOptions.querySelector(".beacon-score").textContent = `안내 ${game.saved}/${variant.goal} · 남은 기회 ${Math.max(0, variant.lives - game.crashed)}`;
}

function handleMiniGame2Click(button) {
  if (!quizState?.game || quizState.solved) return false;
  if (button.dataset.bin !== undefined) { onSortPick(Number(button.dataset.bin), button); return true; }
  if (button.dataset.ox !== undefined) { onOxAnswer(Number(button.dataset.ox)); return true; }
  if (button.dataset.oxRetry !== undefined) { quizFeedback.textContent = ""; startOxRound(); return true; }
  if (button.dataset.beaconRetry !== undefined) { quizFeedback.textContent = ""; startBeacon(); return true; }
  return handleMiniGame3Click(button);
}

// ---------------------------------------------------------------------------
// 새 미니게임 (2026-12-03 추가): 글자 퍼즐(word), 그림 조각(puzzle), 연도 금고(year)
// ---------------------------------------------------------------------------
const HANGUL_INITIALS = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ";
function hangulInitial(ch) {
  const code = ch.charCodeAt(0) - 0xac00;
  return code >= 0 && code < 11172 ? HANGUL_INITIALS[Math.floor(code / 588)] : ch;
}
function renderMiniGame3(variant) {
  const game = quizState.game;
  if (variant.type === "word") {
    const letters = [...variant.answer];
    game.filled = 0;
    game.tiles = shuffle([...letters, ...variant.decoys].map((ch, i) => ({ ch, i })));
    answerOptions.innerHTML = `
      <p class="mini-help">글자 조각을 <b>순서대로</b> 눌러 이름을 완성해 주세요.${variant.initials ? ` 첫소리: <b class="word-initials">${letters.map(hangulInitial).join(" ")}</b>` : ""}</p>
      <div class="word-slots">${letters.map((_, i) => `<span class="word-slot" data-word-slot="${i}"></span>`).join("")}</div>
      <div class="word-tiles">${game.tiles.map((t, k) => `<button class="answer-button word-tile" data-word-tile="${k}" type="button">${escapeHtml(t.ch)}</button>`).join("")}</div>`;
  } else if (variant.type === "puzzle") {
    const n = variant.size;
    let order;
    do { order = shuffle([...Array(n * n).keys()]); } while (order.every((v, i) => v === i));
    game.order = order; game.pick = null; game.moves = 0;
    renderPuzzleGrid(variant);
  } else if (variant.type === "event") {
    renderEventGame(variant);
  } else if (variant.type === "year") {
    game.tries = 0;
    const start = variant.range === "1800년대" ? 1850 : variant.range === "2000년대" ? 2000 : variant.range === "2010년대" ? 2010 : 1950;
    game.digits = String(start).split("").map(Number);
    renderYearSafe(variant);
  }
}
function renderPuzzleGrid(variant) {
  const game = quizState.game; const n = variant.size;
  const img = cards.imageUrl(variant.landmark);
  answerOptions.innerHTML = `
    <p class="mini-help">두 조각을 차례로 눌러 자리를 바꿔 주세요. <b class="puzzle-moves">${game.moves}번 바꿈</b></p>
    ${variant.preview ? `<div class="puzzle-preview"><img src="${img}" alt="완성 그림" /><span>완성 그림</span></div>` : ""}
    <div class="puzzle-grid" style="--n:${n}">
      ${game.order.map((piece, slot) => {
        const x = (piece % n) / (n - 1) * 100, y = Math.floor(piece / n) / (n - 1) * 100;
        return `<button class="answer-button puzzle-piece${game.pick === slot ? " picked" : ""}${piece === slot ? " placed" : ""}" data-puzzle="${slot}" type="button"
          style="background-image:url('${img}');background-size:${n * 100}% ${n * 100}%;background-position:${x}% ${y}%"></button>`;
      }).join("")}
    </div>`;
}
function renderYearSafe(variant) {
  const game = quizState.game; const left = variant.tries - game.tries;
  answerOptions.innerHTML = `
    <p class="mini-help">▲▼ 를 눌러 숫자를 맞춘 뒤 <b>열기</b>를 눌러 주세요.${variant.range ? ` 힌트: <b>${escapeHtml(variant.range)}</b>` : ""} <b class="year-left">남은 기회 ${left}번</b></p>
    <div class="year-safe">
      ${game.digits.map((d, i) => `
        <div class="year-dial">
          <button class="answer-button year-btn" data-year-up="${i}" type="button">▲</button>
          <b class="year-digit">${d}</b>
          <button class="answer-button year-btn" data-year-down="${i}" type="button">▼</button>
        </div>`).join("")}
      <span class="year-unit">년</span>
    </div>
    <button class="answer-button continue year-go" data-year-go type="button">🔐 금고 열기</button>
    <p class="year-msg" aria-live="polite">${game.msg || ""}</p>`;
}
function handleMiniGame3Click(button) {
  const { game, variant } = quizState;
  if (handleEventClick(button)) return true;
  if (button.dataset.wordTile !== undefined) {
    const tile = game.tiles[Number(button.dataset.wordTile)];
    const letters = [...variant.answer];
    if (button.classList.contains("used")) return true;
    if (tile.ch === letters[game.filled]) {
      sfx("tap");
      button.classList.add("used");
      answerOptions.querySelector(`[data-word-slot="${game.filled}"]`).textContent = tile.ch;
      answerOptions.querySelector(`[data-word-slot="${game.filled}"]`).classList.add("filled");
      game.filled += 1;
      if (game.filled === letters.length) {
        answerOptions.querySelectorAll(".word-slot").forEach((s) => s.classList.add("correct"));
        finishMission({ message: `정답입니다! '${variant.answer}' — 잃어버린 이름을 되찾았어요.` });
      }
    } else {
      button.classList.remove("shake"); void button.offsetWidth; button.classList.add("shake"); window.setTimeout(() => button.classList.remove("shake"), 400);
      missMiniGame(`${game.filled + 1}번째 글자가 아니에요.`);
    }
    return true;
  }
  if (button.dataset.puzzle !== undefined) {
    const slot = Number(button.dataset.puzzle);
    if (game.pick === null) { game.pick = slot; sfx("tap"); renderPuzzleGrid(variant); return true; }
    if (game.pick !== slot) {
      [game.order[game.pick], game.order[slot]] = [game.order[slot], game.order[game.pick]];
      game.moves += 1; sfx("page");
    }
    game.pick = null;
    renderPuzzleGrid(variant);
    if (game.order.every((v, i) => v === i)) {
      answerOptions.querySelector(".puzzle-grid")?.classList.add("solved");
      finishMission({ message: `그림이 다시 맞춰졌어요! (${game.moves}번 만에)` });
    }
    return true;
  }
  if (button.dataset.yearUp !== undefined || button.dataset.yearDown !== undefined) {
    const i = Number(button.dataset.yearUp ?? button.dataset.yearDown);
    game.digits[i] = (game.digits[i] + (button.dataset.yearUp !== undefined ? 1 : 9)) % 10;
    sfx("tap"); renderYearSafe(variant);
    return true;
  }
  if (button.dataset.yearGo !== undefined) {
    const guess = Number(game.digits.join(""));
    game.tries += 1;
    if (guess === variant.answer) {
      game.msg = "";
      answerOptions.querySelector(".year-safe")?.classList.add("open");
      const ym = answerOptions.querySelector(".year-msg"); if (ym) ym.textContent = "";
      answerOptions.querySelectorAll(".year-btn, .year-go").forEach((b) => { b.disabled = true; });
      finishMission({ message: `철컥! 금고가 열렸어요. 정답은 ${variant.answer}년이에요.` });
      return true;
    }
    const dir = guess > variant.answer ? "더 옛날이에요 ⬇ (숫자를 줄여 보세요)" : "더 최근이에요 ⬆ (숫자를 늘려 보세요)";
    if (game.tries >= variant.tries) {
      game.tries = 0;
      game.msg = `기회를 다 썼어요. 다시 도전! ${dir}`;
      missMiniGame("");
    } else {
      game.msg = `${guess}년이 아니에요. ${dir}`;
      sfx("wrong");
    }
    renderYearSafe(variant);
    return true;
  }
  return false;
}

// ---------------------------------------------------------------------------
// 사건 속으로 (2026-12-03 추가): 역사 사건을 그 시대 사람이 되어 겪어 보는 선택형 미션
// 단계(step): choice(갈림길) · order(순서대로) · tide(밀물 맞추기) · pack(고르기)
// ---------------------------------------------------------------------------
function todayMD() { const d = new Date(); return `${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; }
function isAnniversary(mission) { return !!mission?.event?.anniversary && mission.event.anniversary === todayMD(); }
function renderEventGame(variant) {
  const game = quizState.game;
  game.step = 0; game.stepDone = false;
  renderEventStep(variant);
}
function renderEventStep(variant) {
  const game = quizState.game; const step = variant.steps[game.step];
  game.stepDone = false; game.picks = []; game.sel = new Set();
  quizFeedback.textContent = "";
  const dots = variant.steps.map((_, i) => `<i class="${i < game.step ? "done" : i === game.step ? "now" : ""}"></i>`).join("");
  const who = step.who ? (story.cast?.[step.who] || parseExtra(step.who)) : null;
  const sayer = who ? `<div class="ev-who">${who.image ? `<img src="${who.image}" alt="" />` : `<span>${who.icon || "🙂"}</span>`}<b>${escapeHtml(who.name)}</b></div>` : "";
  let body = "";
  if (step.kind === "choice") {
    game.order = shuffle(step.choices.map((_, i) => i));
    body = game.order.map((i) => `<button class="answer-button ev-choice" data-ev-choice="${i}" type="button"><span>▸</span>${escapeHtml(step.choices[i][0])}</button>`).join("");
  } else if (step.kind === "order") {
    game.order = shuffle(step.items.map((_, i) => i));
    body = `<p class="mini-help">순서대로 하나씩 눌러 주세요.</p>` + game.order.map((i) => `<button class="answer-button order-item ev-order" data-ev-order="${i}" type="button"><span>·</span>${escapeHtml(step.items[i])}</button>`).join("");
  } else if (step.kind === "tide") {
    body = `<div class="ev-tide"><div class="ev-tide-zone" style="left:${step.zone[0]}%;width:${step.zone[1] - step.zone[0]}%"></div><div class="ev-tide-needle"></div><span class="ev-tide-low">썰물</span><span class="ev-tide-high">밀물</span></div>
      <button class="answer-button continue" data-ev-tide type="button">⚓ 지금!</button>`;
    game.tidePos = 0; game.tideDir = 1;
    window.cancelAnimationFrame(game.tideRaf);
    const tick = () => {
      if (!quizState || quizState.game !== game || game.stepDone || variant.steps[game.step] !== step) return;
      game.tidePos += game.tideDir * (step.speed || 0.9);
      if (game.tidePos >= 100 || game.tidePos <= 0) game.tideDir *= -1;
      const n = answerOptions.querySelector(".ev-tide-needle"); if (n) n.style.left = `${game.tidePos}%`;
      game.tideRaf = window.requestAnimationFrame(tick);
    };
    game.tideRaf = window.requestAnimationFrame(tick);
  } else if (step.kind === "pack") {
    game.order = shuffle(step.items.map((_, i) => i));
    body = `<p class="mini-help">알맞은 것을 모두 고른 뒤 <b>확인</b>을 눌러 주세요.</p><div class="ev-pack">` +
      game.order.map((i) => `<button class="answer-button ev-pack-item" data-ev-pack="${i}" type="button">${escapeHtml(step.items[i][0])}</button>`).join("") +
      `</div><button class="answer-button continue" data-ev-pack-go type="button">확인</button>`;
  }
  answerOptions.innerHTML = `
    <div class="ev-dots">${dots}<em>${game.step + 1} / ${variant.steps.length}</em></div>
    ${step.image ? `<img class="ev-step-img" src="${step.image}" alt="" />` : ""}
    <div class="ev-scene">${sayer}<p>${escapeHtml(fillStory(step.text))}</p></div>
    ${step.ask ? `<p class="ev-ask">${escapeHtml(step.ask)}</p>` : ""}
    ${body}
    <p class="ev-result" aria-live="polite"></p>`;
}
function eventStepOk(variant, message) {
  const game = quizState.game; game.stepDone = true; sfx("correct");
  quizFeedback.textContent = ""; quizFeedback.classList.remove("ok");
  const res = answerOptions.querySelector(".ev-result");
  answerOptions.querySelectorAll("[data-ev-choice],[data-ev-order],[data-ev-pack],[data-ev-pack-go],[data-ev-tide]").forEach((b) => { b.disabled = true; });
  const last = game.step === variant.steps.length - 1;
  if (last) {
    if (res) res.innerHTML = `<b>✓</b> ${escapeHtml(message)}`;
    finishMission({ message: `사건 카드를 얻었어요! ${variant.cardTitle || ""}`.trim() });
  } else if (res) {
    res.innerHTML = `<b>✓</b> ${escapeHtml(message)}<button class="answer-button continue ev-next" data-ev-next type="button">다음 장면 ▶</button>`;
  }
}
function handleEventClick(button) {
  const { game, variant } = quizState;
  if (variant.type !== "event") return false;
  const step = variant.steps[game.step];
  if (button.dataset.evNext !== undefined) { game.step += 1; sfx("page"); renderEventStep(variant); return true; }
  if (game.stepDone) return true;
  if (button.dataset.evChoice !== undefined) {
    const [, correct, feedback] = step.choices[Number(button.dataset.evChoice)];
    if (correct) { button.classList.add("correct"); eventStepOk(variant, feedback); }
    else { button.classList.add("wrong"); button.disabled = true; missMiniGame(`실제로는 달랐어요. ${feedback}`); }
    return true;
  }
  if (button.dataset.evOrder !== undefined) {
    const item = Number(button.dataset.evOrder);
    if (button.classList.contains("picked")) return true;
    if (item !== game.picks.length) {
      button.classList.add("shake"); window.setTimeout(() => button.classList.remove("shake"), 400);
      missMiniGame(`${game.picks.length + 1}번째가 아니에요.`);
      return true;
    }
    game.picks.push(item); sfx("tap");
    button.classList.add("picked"); button.querySelector("span").textContent = String(game.picks.length);
    if (game.picks.length === step.items.length) eventStepOk(variant, step.ok);
    return true;
  }
  if (button.dataset.evTide !== undefined) {
    const p = game.tidePos;
    if (p >= step.zone[0] && p <= step.zone[1]) eventStepOk(variant, step.ok);
    else missMiniGame(p < step.zone[0] ? "아직 물이 덜 찼어요! 배가 갯벌에 걸려요." : "물이 빠지기 시작했어요! 다시 기다려요.");
    return true;
  }
  if (button.dataset.evPack !== undefined) {
    const i = Number(button.dataset.evPack);
    if (game.sel.has(i)) { game.sel.delete(i); button.classList.remove("picked"); } else { game.sel.add(i); button.classList.add("picked"); }
    sfx("tap");
    return true;
  }
  if (button.dataset.evPackGo !== undefined) {
    const need = step.items.map((it, i) => (it[1] ? i : -1)).filter((i) => i >= 0);
    const wrong = [...game.sel].filter((i) => !step.items[i][1]);
    if (wrong.length) { missMiniGame(`'${step.items[wrong[0]][0]}'은(는) ${step.items[wrong[0]][2] || "이번 여행에 맞지 않아요."}`); return true; }
    if (need.some((i) => !game.sel.has(i))) { missMiniGame("아직 빠진 것이 있어요."); return true; }
    eventStepOk(variant, step.ok);
    return true;
  }
  return false;
}

// ── 사건 카드 (앨범 탭) ──
function renderEventCards() {
  const evs = missions.filter((m) => m.event).sort((a, b) => a.event.year - b.event.year);
  const got = evs.filter((m) => isMissionComplete(m.id)).length;
  albumKicker.textContent = "";
  albumTitle.textContent = "사건 카드";
  albumSummary.innerHTML = `모은 사건 카드 <b>${got}/${evs.length}</b>장<br>'사건 속으로' 미션을 끝내면 그 사건의 카드를 얻어요.`;
  albumGrid.hidden = true; albumDetail.hidden = true; albumJournal.hidden = false;
  setAlbumTab("events");
  albumJournal.innerHTML = `<div class="ev-card-grid">${evs.map((m) => {
    const on = isMissionComplete(m.id); const today = isAnniversary(m);
    return `<div class="ev-card ${on ? "on" : ""} ${today ? "today" : ""}">
      <div class="ev-card-img" style="background-image:url('${m.event.image}')"></div>
      <div class="ev-card-body"><em>${m.event.year}${m.event.dateLabel ? ` · ${escapeHtml(m.event.dateLabel)}` : ""}</em><b>${on ? escapeHtml(m.event.name) : "??? 사건"}</b>
      <small>${on ? escapeHtml(m.explain || "") : `${escapeHtml(chapterById.get(m.chapter)?.name || "")}의 '사건 속으로' 미션을 끝내면 열려요.`}</small>
      ${today ? "<span class=\"ev-today\">🎉 오늘의 역사</span>" : ""}</div></div>`;
  }).join("")}</div>`;
}
// 오늘이 사건 기념일이면 한 번 알려 줍니다.
function announceAnniversary() {
  const m = missions.find((x) => isAnniversary(x));
  if (!m) return;
  const key = `anniv:${new Date().getFullYear()}-${todayMD()}`;
  if ((save.storySeen || []).includes(key)) return;
  save.storySeen.push(key); persist();
  const tell = () => (gameIntro.classList.contains("closed") && !document.querySelector(".restore-cine, #story-box:not([hidden])") ? showToast("🎉 오늘의 역사", `${m.event.year}년 오늘, ${m.event.name}! '${m.title}' 미션이 특별히 열려 있어요.`, { duration: 6000 }) : window.setTimeout(tell, 1500));   // 첫 화면과 오프닝을 가리지 않게, 지도가 열리면 알려 줘요
  window.setTimeout(tell, 2500);
}

// ---------------------------------------------------------------------------
// 유물 진열장: 랜드마크 카드를 얻으면 그곳의 유물이 열립니다. 누르면 3D 로 돌려 봐요(artifact-viewer.js).
// ---------------------------------------------------------------------------
function renderArtifacts() {
  const list = window.INCHEON_GO_ARTIFACTS || [];
  const owned = (a) => { const l = landmarkById.get(a.landmark); return Boolean(l && getCardState(l).owned); };
  const got = list.filter(owned).length;
  albumKicker.textContent = "";
  albumTitle.textContent = "유물 진열장";
  albumSummary.innerHTML = `모은 유물 <b>${got}/${list.length}</b>점<br>랜드마크 카드를 얻으면 그곳의 유물이 진열장에 놓여요. 유물을 누르면 3D 로 돌려 볼 수 있어요.`;
  albumGrid.hidden = true; albumDetail.hidden = true; albumJournal.hidden = false;
  setAlbumTab("artifacts");
  albumJournal.innerHTML = `<div class="artifact-grid">${list.map((a) => {
    const on = owned(a); const l = landmarkById.get(a.landmark);
    return `<button type="button" class="artifact-card ${on ? "on" : ""}" ${on ? `data-artifact="${a.id}"` : "disabled"}>
      <span class="artifact-thumb"><img src="${a.image}" alt="" loading="lazy" /></span>
      <b>${on ? escapeHtml(a.name) : "??? 유물"}</b><small>${on ? escapeHtml(a.era) : `${escapeHtml(l?.name || "")} 카드를 얻으면 열려요`}</small></button>`;
  }).join("")}</div>`;
}
albumJournal.addEventListener("click", (event) => {
  const card = event.target.closest("[data-artifact]");
  if (!card) return;
  sfx("page");
  window.dispatchEvent(new CustomEvent("incheon-go:artifact-view", { detail: { id: card.dataset.artifact } }));
});

// ---------------------------------------------------------------------------
// 등불의 계보 (story.bridges): 두 지역의 결말을 모두 본 뒤 열리는 연결 이야기
// ---------------------------------------------------------------------------
function isBridgeReady(bridge) {
  return (bridge.needs || []).every((key) => save.storySeen.includes(`${gameMode}:${key}`));
}
function playBridges(onDone) {
  const ready = (story.bridges || []).filter((b) => isBridgeReady(b) && !save.storySeen.includes(`${gameMode}:bridge:${b.id}`));
  if (!ready.length) { onDone?.(); return; }
  // 이야기마다 앞에 '등불 잇기' 장면(three.js): 등불이 지도 위를 건너가요
  const chain = ([bridge, ...rest]) => {
    if (!bridge) { onDone?.(); return; }
    playCinematic("playLanternRelay", bridge, () => playStory(`bridge:${bridge.id}`, bridge.lines, () => chain(rest)));
  };
  chain(ready);
}

// ---------------------------------------------------------------------------
// 휴대폰 '뒤로' 단추: 게임 페이지를 바로 떠나지 않고, 맨 위에 열린 창(역·열차·걷기·도감 등)부터 닫아요.
// 닫을 창이 없을 때만 원래대로 뒤로 가요.
// ---------------------------------------------------------------------------
{
  // 안쪽(위에 겹친) 창부터: 걷기 카드 → 역 안내판 → 도착 화면 → 지도 고르기 → 각종 창 → 역·열차·걷기 장면
  const BACK_CLOSE = ["[data-av-x]", "[data-av-close]", "#share-close", "#gallery-close", "#album-close", "[data-w-ok]", '.station-panel [data-st="shut"]',
    '.ride-done [data-ride="close"]', "[data-pick-cancel]", "#close-quiz", "#transit-close", '.tlive [data-tl="card-close"]', '.tlive [data-tl="close"]',
    '.station [data-st="quit"]', '[data-ride="stop"]', "[data-h-close]", "[data-w-close]"];
  // 대화·정답 뒤 연출·예절 문제처럼 '닫기'가 없는 장면에서는 뒤로를 그냥 삼켜요(게임을 떠나지 않게)
  const HOLD = () => !storyBox.hidden || sequenceBusy || !!document.querySelector(".manner");
  const shown = (el) => el && !el.closest("[hidden]") && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== "hidden";
  let armed = false;
  // 주소의 #continue=… (이어하기 코드)는 새 기록 칸에 옮기지 않아요 — 뒤로 갔다가 새로고침하면 옛 기록을 다시 가져오라고 묻지 않게
  const arm = () => { if (armed) return; armed = true; try { history.pushState({ incheonGoBack: 1 }, "", location.pathname + location.search); } catch { armed = false; } };
  for (const ev of ["pointerup", "keydown"]) document.addEventListener(ev, arm, { capture: true });   // 브라우저는 사용자가 누른 뒤에 넣은 기록만 '뒤로'에 써요
  window.addEventListener("popstate", () => {
    if (!armed) return;
    armed = false;
    const walkMore = document.querySelector(".walk-actions.open .walk-more");
    if (walkMore) { walkMore.click(); arm(); return; }
    for (const sel of BACK_CLOSE) {
      const b = [...document.querySelectorAll(sel)].find(shown);
      if (b) { b.click(); arm(); return; }
    }
    if (HOLD()) { arm(); return; }
    history.back();   // 닫을 창이 없으면 진짜로 뒤로
  });
}
