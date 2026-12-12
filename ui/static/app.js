const $ = (selector) => document.querySelector(selector);
const cipherSelect = $("#cipher-select");
const modeSelect = $("#operation-select");
const keyConfig = $("#key-config");
const inputText = $("#input-text");
const outputText = $("#output-text");
const traceList = $("#trace-list");
const samples = {
  polybius: { text: "Meet at the north gate" },
  rail_fence: { text: "Meet at the north gate", key: { rails: 3 } },
  xor_fixed: { text: "A quiet signal.", key: { key: "SECRETKEY" } },
  nihilist: { text: "Meet at noon", key: { key: "ORBIT", square_key: "CIPHER" } },
  rsa: { text: "HELLO", key: { p: 61, q: 53 } },
};

let rsaKeyPair = null;
let traceTimer = null;
let labTrace = [];
let traceShown = 0;
let solutionTimer = null;
let questPlayerId = storageGet("cipherquest-player") || makeId();
let activeChallenge = null;
let questState = null;
let isBonus = false;
storageSet("cipherquest-player", questPlayerId);

function storageGet(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}
function storageSet(key, value) {
  try { localStorage.setItem(key, value); } catch { /* Storage can be disabled by the browser. */ }
}
function makeId() {
  return window.crypto && crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(36).slice(2)}`;
}
function h(tag, attributes = {}, text = "") {
  const element = document.createElement(tag);
  Object.entries(attributes).forEach(([name, value]) => {
    if (name === "className") element.className = value;
    else element.setAttribute(name, value);
  });
  if (text) element.textContent = text;
  return element;
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  storageSet("cipherquest-theme", theme);
  $("#theme-toggle").setAttribute("aria-label", theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
}
setTheme(storageGet("cipherquest-theme") || "light");
$("#theme-toggle").addEventListener("click", () => {
  setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
});

function keyField(label, id, value, type = "text", min) {
  const wrapper = h("label", { className: "field" }, label);
  const attrs = { id, type, value };
  if (min !== undefined) attrs.min = String(min);
  wrapper.append(h("input", attrs));
  return wrapper;
}
function miniGrid() {
  const grid = h("div", { className: "polybius-grid mini-grid", "aria-label": "Polybius square reference" });
  ["", "1", "2", "3", "4", "5", "1", "A", "B", "C", "D", "E", "2", "F", "G", "H", "I", "K", "3", "L", "M", "N", "O", "P", "4", "Q", "R", "S", "T", "U", "5", "V", "W", "X", "Y", "Z"].forEach((value, index) => {
    grid.append(h(index < 6 || (index - 6) % 6 === 0 ? "b" : "span", {}, value));
  });
  return grid;
}

function buildKeyConfig(cipher) {
  keyConfig.replaceChildren();
  keyConfig.classList.remove("key-config");
  void keyConfig.offsetWidth;
  keyConfig.classList.add("key-config");
  if (cipher === "polybius") {
    keyConfig.append(h("p", { className: "key-note" }, "No key required. J maps to I; / separates words."), miniGrid());
  } else if (cipher === "rail_fence") {
    keyConfig.append(keyField("Number of rails (minimum 2)", "key-rails", "3", "number", 2));
    keyConfig.append(h("p", { className: "key-note" }, "Spaces count as characters. Preview updates from your input."));
    keyConfig.append(h("div", { className: "rail-preview", id: "rail-preview", "aria-live": "polite" }));
  } else if (cipher === "xor_fixed") {
    keyConfig.append(keyField("Fixed key", "key-xor", "SECRETKEY"));
    keyConfig.append(h("p", { className: "key-note" }, "Repeating fixed key · default SECRETKEY · output is hexadecimal."));
  } else if (cipher === "nihilist") {
    const row = h("div", { className: "field-row" });
    row.append(keyField("Cipher keyword", "key-nihilist", "ORBIT"));
    row.append(keyField("Square keyword", "key-square", "CIPHER"));
    keyConfig.append(row, h("p", { className: "key-note" }, "Ciphertext is coordinate sums. Non-letters and spaces are omitted."));
  } else {
    const row = h("div", { className: "field-row" });
    row.append(keyField("Prime p", "rsa-p", "61", "number", 2));
    row.append(keyField("Prime q", "rsa-q", "53", "number", 2));
    const keyFields = h("div", { className: "rsa-keys", id: "rsa-key-fields" });
    keyFields.append(
      keyField("Public exponent e", "rsa-e", "", "number", 1),
      keyField("Private exponent d", "rsa-d", "", "number", 1),
      keyField("Modulus n", "rsa-n", "", "number", 2),
    );
    const generate = h("button", { className: "button button-secondary", id: "generate-keys", type: "button" }, "Generate RSA keys");
    generate.addEventListener("click", generateRSAKeys);
    [row.querySelector("#rsa-p"), row.querySelector("#rsa-q")].forEach((input) => {
      input.addEventListener("input", () => {
        ["rsa-e", "rsa-d", "rsa-n"].forEach((id) => { $(`#${id}`).value = ""; });
        rsaKeyPair = null;
      });
    });
    keyConfig.append(row, generate, keyFields, h("p", { className: "key-note" }, "Educational RSA only. Generated key values fill e, d, and n."));
  }
  updateRunLabel();
  updateRailPreview();
}

function updateRailPreview() {
  const preview = $("#rail-preview");
  if (!preview) return;
  preview.replaceChildren();
  const railsInput = $("#key-rails");
  const rails = Math.max(2, Math.min(Number(railsInput && railsInput.value) || 3, 6));
  const chars = (inputText.value || "CIPHER").slice(0, 22);
  const pattern = [];
  let row = 0;
  let direction = 1;
  for (let i = 0; i < chars.length; i += 1) {
    pattern.push(row);
    if (row === 0) direction = 1;
    else if (row === rails - 1) direction = -1;
    row += direction;
  }
  const rows = Array.from({ length: rails }, () => []);
  chars.split("").forEach((char, index) => {
    for (let rail = 0; rail < rails; rail += 1) rows[rail].push(pattern[index] === rail ? char : "·");
  });
  rows.forEach((items, index) => {
    preview.append(h("span", { className: "rail-label" }, String(index + 1)));
    preview.append(h("code", {}, items.join(" ")));
  });
}

function getLabKey() {
  const cipher = cipherSelect.value;
  if (cipher === "polybius") return {};
  if (cipher === "rail_fence") return { rails: Number($("#key-rails").value) };
  if (cipher === "xor_fixed") return { key: $("#key-xor").value };
  if (cipher === "nihilist") return { key: $("#key-nihilist").value, square_key: $("#key-square").value };
  const p = Number($("#rsa-p").value);
  const q = Number($("#rsa-q").value);
  const e = $("#rsa-e").value;
  const d = $("#rsa-d").value;
  const n = $("#rsa-n").value;
  if (modeSelect.value === "encrypt") {
    return e && n ? { e: Number(e), n: Number(n) } : { p, q };
  }
  return d && n ? { d: Number(d), n: Number(n) } : { p, q };
}
function updateRunLabel() {
  const button = $("#run-cipher");
  button.firstChild.textContent = `Run ${modeSelect.value === "encrypt" ? "encryption" : "decryption"} `;
}
cipherSelect.addEventListener("change", () => {
  rsaKeyPair = null;
  buildKeyConfig(cipherSelect.value);
  inputText.addEventListener("input", updateRailPreview);
  keyConfig.addEventListener("input", updateRailPreview);
});
modeSelect.addEventListener("change", updateRunLabel);
buildKeyConfig(cipherSelect.value);

$("#load-example").addEventListener("click", () => {
  const sample = samples[cipherSelect.value];
  inputText.value = sample.text;
  if (sample.key && cipherSelect.value === "rail_fence") $("#key-rails").value = sample.key.rails;
  if (sample.key && cipherSelect.value === "xor_fixed") $("#key-xor").value = sample.key.key;
  if (sample.key && cipherSelect.value === "nihilist") {
    $("#key-nihilist").value = sample.key.key;
    $("#key-square").value = sample.key.square_key;
  }
  if (cipherSelect.value === "rsa") {
    $("#rsa-p").value = sample.key.p;
    $("#rsa-q").value = sample.key.q;
    $("#rsa-e").value = "";
    $("#rsa-d").value = "";
    $("#rsa-n").value = "";
    rsaKeyPair = null;
  }
  updateRailPreview();
});

async function postJSON(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || "The request could not be completed.");
  return data;
}

async function generateRSAKeys() {
  const button = $("#generate-keys");
  button.disabled = true;
  button.textContent = "Generating…";
  $("#lab-error").textContent = "";
  try {
    const result = await postJSON("/api/keys/rsa", { p: Number($("#rsa-p").value), q: Number($("#rsa-q").value) });
    if (!result.success) throw new Error(result.error);
    rsaKeyPair = result;
    $("#rsa-e").value = result.public_key[0];
    $("#rsa-n").value = result.public_key[1];
    $("#rsa-d").value = result.private_key[0];
    showTrace(result.trace || []);
  } catch (error) {
    $("#lab-error").textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "Generate RSA keys";
  }
}

$("#run-cipher").addEventListener("click", async () => {
  $("#lab-error").textContent = "";
  const button = $("#run-cipher");
  button.disabled = true;
  try {
    const result = await postJSON("/api/cipher", {
      cipher: cipherSelect.value,
      mode: modeSelect.value,
      text: inputText.value,
      key_data: getLabKey(),
      enable_trace: true,
    });
    if (!result.success) throw new Error(result.error);
    outputText.textContent = Array.isArray(result.output) ? result.output.join(" ") : result.output;
    outputText.classList.remove("placeholder");
    showTrace(result.trace);
  } catch (error) {
    $("#lab-error").textContent = error.message;
    outputText.textContent = "The operation could not be completed.";
    outputText.classList.add("placeholder");
    showTrace([]);
  } finally {
    button.disabled = false;
  }
});

$("#copy-output").addEventListener("click", async () => {
  if (outputText.classList.contains("placeholder")) return;
  try {
    await navigator.clipboard.writeText(outputText.textContent);
    $("#copy-output").textContent = "Copied";
    setTimeout(() => { $("#copy-output").textContent = "Copy output"; }, 1200);
  } catch {
    $("#lab-error").textContent = "Clipboard access was unavailable. Select and copy the output manually.";
  }
});
$("#swap-output").addEventListener("click", () => {
  if (outputText.classList.contains("placeholder")) return;
  inputText.value = outputText.textContent;
  modeSelect.value = modeSelect.value === "encrypt" ? "decrypt" : "encrypt";
  modeSelect.dispatchEvent(new Event("change"));
  updateRailPreview();
});

function renderTrace(target, steps) {
  target.replaceChildren();
  if (!steps.length) {
    target.append(h("p", { className: "empty-note" }, "No trace steps are available."));
    return;
  }
  steps.forEach((step, index) => {
    const item = h("article", { className: "trace-step" });
    item.style.animationDelay = `${Math.min(index * 38, 500)}ms`;
    item.append(h("span", { className: "trace-number" }, String(step.step)));
    const copy = h("div", { className: "trace-copy" });
    copy.append(h("strong", {}, step.title), h("p", {}, step.detail));
    item.append(copy);
    target.append(item);
  });
}
function revealSteps(target, count) {
  target.querySelectorAll(".trace-step").forEach((step, index) => step.classList.toggle("visible", index < count));
}
function showTrace(steps) {
  clearInterval(traceTimer);
  labTrace = steps;
  traceShown = 0;
  renderTrace(traceList, steps);
  $("#play-trace").disabled = !steps.length;
  $("#pause-trace").disabled = !steps.length;
  $("#next-trace").disabled = !steps.length;
  $("#show-all").disabled = !steps.length;
}
function showAllTrace(target, steps) {
  revealSteps(target, steps.length);
}
$("#show-all").addEventListener("click", () => {
  clearInterval(traceTimer);
  traceShown = labTrace.length;
  showAllTrace(traceList, labTrace);
});
$("#next-trace").addEventListener("click", () => {
  clearInterval(traceTimer);
  traceShown = Math.min(traceShown + 1, labTrace.length);
  revealSteps(traceList, traceShown);
});
$("#play-trace").addEventListener("click", () => {
  clearInterval(traceTimer);
  if (traceShown >= labTrace.length) {
    traceShown = 0;
    revealSteps(traceList, traceShown);
  }
  traceTimer = setInterval(() => {
    traceShown = Math.min(traceShown + 1, labTrace.length);
    revealSteps(traceList, traceShown);
    if (traceShown >= labTrace.length) clearInterval(traceTimer);
  }, 420);
});
$("#pause-trace").addEventListener("click", () => clearInterval(traceTimer));

const modeButtons = Array.from(document.querySelectorAll(".mode-tab"));
modeButtons.forEach((button, index) => {
  button.addEventListener("click", () => {
    modeButtons.forEach((tab) => tab.classList.toggle("active", tab === button));
    document.querySelectorAll(".mode-panel").forEach((panel) => {
      const active = panel.id === `${button.dataset.mode}-panel`;
      panel.hidden = !active;
      panel.classList.toggle("active", active);
    });
    const indicator = $(".tab-indicator");
    indicator.style.width = `${button.offsetWidth}px`;
    indicator.style.transform = `translateX(${button.offsetLeft}px)`;
    if (button.dataset.mode === "quest") startQuest();
  });
});
window.addEventListener("resize", () => {
  const active = $(".mode-tab.active");
  if (active) {
    $(".tab-indicator").style.width = `${active.offsetWidth}px`;
    $(".tab-indicator").style.transform = `translateX(${active.offsetLeft}px)`;
  }
});
$("#open-reference").addEventListener("click", () => $('[data-mode="reference"]').click());

function saveQuestProgress(challenge) {
  if (isBonus || !questState) return;
  let solved = false;
  if (challenge && challenge.level === questState.level) solved = Boolean(challenge.solved);
  else {
    try { solved = Boolean(JSON.parse(storageGet("cipherquest-progress") || "{}").solved); } catch { solved = false; }
  }
  storageSet("cipherquest-progress", JSON.stringify({
    level: questState.level,
    score: questState.score,
    streak: questState.streak,
    completed: questState.completed,
    solved,
  }));
}
function renderChallenge(challenge, state = {}) {
  activeChallenge = challenge;
  questState = state;
  isBonus = Boolean(challenge.bonus);
  const highest = Number(state.level || challenge.level || 1);
  $("#mission-type").textContent = challenge.cipher_type.replace("_", " ").toUpperCase();
  $("#mission-title").textContent = challenge.title;
  $("#mission-briefing").textContent = challenge.briefing;
  $("#intercepted-text").textContent = challenge.ciphertext_display;
  $("#key-clue").textContent = challenge.key_clue;
  $("#mission-index").textContent = isBonus ? "ENDLESS CHALLENGE" : `MISSION ${String(challenge.level).padStart(2, "0")}`;
  $("#level-label").textContent = isBonus ? "RANDOM / ENDLESS" : `MISSION ${String(challenge.level).padStart(2, "0")} / ${challenge.total_levels}`;
  $("#progress-value").textContent = isBonus ? "ENDLESS" : `${Math.round((highest / challenge.total_levels) * 100)}%`;
  $("#progress-fill").style.width = isBonus ? "100%" : `${(highest / challenge.total_levels) * 100}%`;
  $("#score-value").textContent = String(state.score ?? challenge.score ?? 0).padStart(3, "0");
  $("#streak-value").textContent = String(state.streak ?? challenge.streak ?? 0).padStart(2, "0");
  const streakSuffix = h("small", {}, " in a row");
  $("#streak-value").append(streakSuffix);
  $("#hints-remaining").textContent = `${challenge.hints_remaining} left`;
  $("#hint-history").replaceChildren();
  (challenge.used_hints || []).forEach((hint, index) => {
    const item = h("div", { className: "hint-item" });
    item.append(h("span", {}, `HINT ${index + 1} · −${[5, 10, 15][index]} POINTS`), h("div", {}, hint));
    $("#hint-history").append(item);
  });
  document.querySelectorAll(".hint-button").forEach((button) => {
    const tier = Number(button.dataset.tier);
    button.disabled = challenge.solved || tier !== (challenge.hints_used || 0) + 1 || tier > challenge.hints_remaining + (challenge.hints_used || 0);
  });
  $("#quest-answer").value = "";
  $("#quest-feedback").textContent = "";
  $("#quest-feedback").className = "quest-feedback";
  $(".mission-card").classList.remove("stage-clear");
  $("#verify-answer").disabled = challenge.solved;
  $("#next-mission").hidden = !challenge.solved || isBonus || challenge.level < highest || Boolean(state.completed);
  $("#solution-button").hidden = !challenge.solved;
  $("#bonus-challenge").hidden = isBonus;
  $("#return-campaign").hidden = !isBonus;
  $("#quest-content").hidden = false;
  $("#level-dots").replaceChildren();
  ["Polybius", "Rail Fence", "Fixed-Key XOR", "Nihilist", "RSA"].forEach((name, index) => {
    const dot = h("button", { className: `level-dot ${index < highest - 1 ? "done" : ""} ${index + 1 === challenge.level && !isBonus ? "current" : ""}`, type: "button", title: `Stage ${index + 1}: ${name}`, "aria-label": `Select stage ${index + 1}: ${name}` });
    dot.disabled = isBonus || index + 1 > highest;
    dot.addEventListener("click", () => selectStage(index + 1));
    $("#level-dots").append(dot);
  });
  if (challenge.solved) showFeedback(state.completed ? "Quest complete — all five stages cleared." : "Mission solved. Review the trace or continue.", false);
  saveQuestProgress(challenge);
}

function showFeedback(message, isError) {
  const feedback = $("#quest-feedback");
  feedback.textContent = message;
  feedback.className = `quest-feedback pop${isError ? " error" : ""}`;
}
async function startQuest() {
  try {
    const progressText = storageGet("cipherquest-progress");
    let result;
    if (progressText) {
      let progress;
      try { progress = JSON.parse(progressText); } catch { progress = null; }
      if (progress && typeof progress === "object") {
        result = await postJSON("/api/quest/restore", { player_id: questPlayerId, progress });
      }
    }
    if (!result) {
      const response = await fetch(`/api/quest/start?player_id=${encodeURIComponent(questPlayerId)}`);
      result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Could not load quest.");
    }
    renderChallenge(result.challenge, result);
  } catch (error) {
    showFeedback(error.message, true);
  }
}
async function selectStage(stage) {
  try {
    const result = await postJSON("/api/quest/stage", { player_id: questPlayerId, stage });
    renderChallenge(result.challenge, result);
  } catch (error) {
    showFeedback(error.message, true);
  }
}

document.querySelectorAll(".hint-button").forEach((button) => {
  button.addEventListener("click", async () => {
    try {
      const tier = Number(button.dataset.tier);
      const endpoint = isBonus ? "/api/quest/bonus/hint" : "/api/quest/hint";
      const result = await postJSON(endpoint, { player_id: questPlayerId, tier });
      const item = h("div", { className: "hint-item" });
      item.append(h("span", {}, `HINT ${result.tier} · −${result.penalty} POINTS`), h("div", {}, result.hint));
      $("#hint-history").append(item);
      $("#hints-remaining").textContent = `${result.hints_remaining} left`;
      document.querySelectorAll(".hint-button").forEach((hintButton) => {
        hintButton.disabled = Number(hintButton.dataset.tier) !== result.tier + 1;
      });
    } catch (error) {
      showFeedback(error.message, true);
    }
  });
});

async function verifyAnswer() {
  try {
    const endpoint = isBonus ? "/api/quest/bonus/verify" : "/api/quest/verify";
    const result = await postJSON(endpoint, { player_id: questPlayerId, answer: $("#quest-answer").value });
    if (questState) {
      questState.score = result.score;
      questState.streak = result.streak;
      if (result.correct && !isBonus) {
        questState.challenge = activeChallenge;
        questState.challenge.solved = true;
      }
    }
    $("#score-value").textContent = String(result.score).padStart(3, "0");
    $("#streak-value").textContent = String(result.streak).padStart(2, "0");
    $("#streak-value").append(h("small", {}, " in a row"));
    if (result.correct) {
      activeChallenge.solved = true;
      showFeedback(result.already_solved ? "Already verified." : `Correct. +${result.points_awarded} points.`, false);
      $(".mission-card").classList.remove("wrong-answer");
      document.querySelectorAll(".hint-button").forEach((button) => { button.disabled = true; });
      $("#verify-answer").disabled = true;
      $("#next-mission").hidden = isBonus || activeChallenge.level < Number(questState.level);
      $("#solution-button").hidden = false;
      if (!isBonus) saveQuestProgress(activeChallenge);
      $(".mission-card").classList.add("stage-clear");
    } else {
      showFeedback("Not quite. Recheck the clue or reveal a hint.", true);
      const card = $(".mission-card");
      card.classList.remove("wrong-answer");
      void card.offsetWidth;
      card.classList.add("wrong-answer");
      if (questState) questState.streak = 0;
      $("#streak-value").textContent = "00";
      $("#streak-value").append(h("small", {}, " in a row"));
      saveQuestProgress(activeChallenge);
    }
  } catch (error) {
    showFeedback(error.message, true);
  }
}
$("#verify-answer").addEventListener("click", verifyAnswer);
$("#quest-answer").addEventListener("keydown", (event) => {
  if (event.key === "Enter") verifyAnswer();
});

$("#next-mission").addEventListener("click", async () => {
  try {
    const result = await postJSON("/api/quest/next", { player_id: questPlayerId });
    if (result.completed) {
      questState = result;
      activeChallenge = result.challenge;
      activeChallenge.solved = true;
      $("#mission-title").textContent = "All five missions complete";
      $("#mission-briefing").textContent = "Every stage is clear. Start an endless challenge or reset to train again.";
      $("#intercepted-text").textContent = "QUEST COMPLETE";
      $("#key-clue").textContent = "Excellent work, analyst.";
      $("#mission-type").textContent = "CAMPAIGN COMPLETE";
      $("#mission-index").textContent = "ALL STAGES CLEARED";
      $("#progress-value").textContent = "100%";
      $("#progress-fill").style.width = "100%";
      $("#next-mission").hidden = true;
      $("#verify-answer").disabled = true;
      document.querySelectorAll(".hint-button").forEach((button) => { button.disabled = true; });
      $("#solution-button").hidden = false;
      showFeedback("Quest complete — all five stages cleared.", false);
      saveQuestProgress(null);
      return;
    }
    renderChallenge(result.challenge, result);
  } catch (error) {
    showFeedback(error.message, true);
  }
});
$("#bonus-challenge").addEventListener("click", async () => {
  try {
    renderChallenge(await postJSON("/api/quest/bonus", { player_id: questPlayerId }), questState || {});
  } catch (error) {
    showFeedback(error.message, true);
  }
});
$("#return-campaign").addEventListener("click", async () => {
  try {
    const response = await fetch(`/api/quest/campaign?player_id=${encodeURIComponent(questPlayerId)}`);
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Could not return to the quest.");
    renderChallenge(result.challenge, result);
  } catch (error) {
    showFeedback(error.message, true);
  }
});
$("#reset-quest").addEventListener("click", async () => {
  if (!confirm("Reset quest stage, score, and streak?")) return;
  try {
    const result = await postJSON("/api/quest/reset", { player_id: questPlayerId });
    storageSet("cipherquest-progress", "");
    renderChallenge(result.challenge, result);
  } catch (error) {
    showFeedback(error.message, true);
  }
});

function prepareSolutionTrace(steps) {
  clearInterval(solutionTimer);
  renderTrace($("#solution-trace"), steps);
  let shown = 0;
  const target = $("#solution-trace");
  $("#solution-next").onclick = () => {
    clearInterval(solutionTimer);
    shown = Math.min(shown + 1, steps.length);
    revealSteps(target, shown);
  };
  $("#solution-all").onclick = () => {
    clearInterval(solutionTimer);
    shown = steps.length;
    showAllTrace(target, steps);
  };
  $("#solution-play").onclick = () => {
    clearInterval(solutionTimer);
    if (shown >= steps.length) {
      shown = 0;
      revealSteps(target, shown);
    }
    solutionTimer = setInterval(() => {
      shown = Math.min(shown + 1, steps.length);
      revealSteps(target, shown);
      if (shown >= steps.length) clearInterval(solutionTimer);
    }, 420);
  };
  $("#solution-pause").onclick = () => clearInterval(solutionTimer);
}
$("#solution-button").addEventListener("click", async () => {
  try {
    const route = isBonus ? "/api/quest/bonus/solution" : "/api/quest/solution";
    const response = await fetch(`${route}?player_id=${encodeURIComponent(questPlayerId)}`);
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Could not load the solution trace.");
    $("#solution-output").textContent = `Recovered plaintext: ${result.output}`;
    prepareSolutionTrace(result.trace);
    $("#solution-dialog").showModal();
  } catch (error) {
    showFeedback(error.message, true);
  }
});
$("#close-dialog").addEventListener("click", () => $("#solution-dialog").close());
$("#solution-dialog").addEventListener("click", (event) => {
  if (event.target === $("#solution-dialog")) $("#solution-dialog").close();
});
