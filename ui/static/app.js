const $ = (selector) => document.querySelector(selector);
const cipherSelect = $("#cipher-select");
const modeSelect = $("#operation-select");
const keyConfig = $("#key-config");
const inputText = $("#input-text");
const outputText = $("#output-text");
const traceList = $("#trace-list");
const examples = {
  caesar: { text: "Meet me at the station.", key: { shift: 3 } },
  columnar: { text: "MEET AT THE OLD STATION", key: { key: "ORBIT", pad_char: "X" } },
  xor: { text: "A quiet signal.", key: { key: "NOVA" } },
  hill: { text: "MEETATNOON", key: { matrix: [[3, 3], [2, 5]] } },
  rsa: { text: "HELLO", key: { p: 61, q: 53 } },
};
let rsaKeyPair = null;
let traceTimer = null;
let questPlayerId = localStorage.getItem("cipherquest-player") || crypto.randomUUID();
let activeChallenge = null;
let isBonus = false;
localStorage.setItem("cipherquest-player", questPlayerId);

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
  localStorage.setItem("cipherquest-theme", theme);
  $("#theme-toggle").setAttribute("aria-label", theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
}
setTheme(localStorage.getItem("cipherquest-theme") || "light");
$("#theme-toggle").addEventListener("click", () => {
  setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
});

function keyField(label, id, value, type = "text") {
  const wrapper = h("label", { className: "field" }, label);
  const input = h("input", { id, type, value });
  wrapper.append(input);
  return wrapper;
}

function buildKeyConfig(cipher) {
  keyConfig.replaceChildren();
  keyConfig.classList.remove("key-config");
  void keyConfig.offsetWidth;
  keyConfig.classList.add("key-config");
  if (cipher === "caesar") {
    keyConfig.append(keyField("Shift amount", "key-shift", "3", "number"));
  } else if (cipher === "columnar") {
    const row = h("div", { className: "field-row" });
    row.append(keyField("Keyword", "key-keyword", "ORBIT"));
    row.append(keyField("Padding character", "key-pad", "X"));
    keyConfig.append(row);
  } else if (cipher === "xor") {
    keyConfig.append(keyField("Repeating key", "key-xor", "NOVA"));
    keyConfig.append(h("p", { className: "key-note" }, "The key repeats to match the message length."));
  } else if (cipher === "hill") {
    const controls = h("div", { className: "matrix-controls" });
    const sizeLabel = h("label", { className: "field" }, "Matrix size");
    const size = h("select", { id: "matrix-size" });
    size.append(new Option("2 × 2", "2"), new Option("3 × 3", "3"));
    size.addEventListener("change", renderMatrix);
    sizeLabel.append(size);
    controls.append(sizeLabel);
    keyConfig.append(controls);
    renderMatrix();
  } else {
    const row = h("div", { className: "field-row" });
    row.append(keyField("Prime p", "rsa-p", "61", "number"));
    row.append(keyField("Prime q", "rsa-q", "53", "number"));
    const generate = h("button", { className: "button button-secondary", type: "button" }, "Generate keys");
    generate.addEventListener("click", generateRSAKeys);
    keyConfig.append(row, generate);
    const keyFields = h("div", { className: "rsa-keys", id: "rsa-key-fields" });
    keyConfig.append(keyFields);
    renderRSAKeyFields();
    keyConfig.append(h("p", { className: "key-note" }, "Educational RSA uses small primes; never use these keys to protect real data."));
  }
  updateRunLabel();
}

function renderMatrix() {
  const sizeSelect = $("#matrix-size");
  if (!sizeSelect) return;
  const size = Number(sizeSelect.value);
  const previous = Array.from(keyConfig.querySelectorAll(".matrix-grid input"), (input) => input.value);
  const grid = h("div", { className: "matrix-grid" });
  grid.style.gridTemplateColumns = `repeat(${size}, 47px)`;
  for (let row = 0; row < size; row += 1) {
    for (let col = 0; col < size; col += 1) {
      const defaultValue = size === 2 ? [[3, 3], [2, 5]][row][col] : (row === col ? 1 : 0);
      grid.append(h("input", {
        type: "number",
        "aria-label": `Matrix row ${row + 1}, column ${col + 1}`,
        value: previous[row * size + col] || defaultValue,
      }));
    }
  }
  const old = keyConfig.querySelector(".matrix-grid");
  if (old) old.replaceWith(grid);
  else keyConfig.append(grid);
}

function renderRSAKeyFields() {
  const container = $("#rsa-key-fields");
  if (!container) return;
  container.replaceChildren();
  if (!rsaKeyPair) return;
  const key = modeSelect.value === "encrypt" ? rsaKeyPair.public_key : rsaKeyPair.private_key;
  const wrapper = h("label", { className: "field" }, modeSelect.value === "encrypt" ? "Public key (e, n)" : "Private key (d, n)");
  wrapper.append(h("input", { id: "rsa-selected-key", value: key.join(", ") }));
  container.append(wrapper);
}

function getLabKey() {
  if (cipherSelect.value === "caesar") return { shift: Number($("#key-shift").value) };
  if (cipherSelect.value === "columnar") return { key: $("#key-keyword").value, pad_char: $("#key-pad").value };
  if (cipherSelect.value === "xor") return { key: $("#key-xor").value };
  if (cipherSelect.value === "hill") {
    const size = Number($("#matrix-size").value);
    const values = Array.from(keyConfig.querySelectorAll(".matrix-grid input"), (input) => Number(input.value));
    return { matrix: Array.from({ length: size }, (_, row) => values.slice(row * size, (row + 1) * size)) };
  }
  if ($("#rsa-selected-key")) {
    const key = $("#rsa-selected-key").value.split(/[,\s]+/).filter(Boolean).map(Number);
    return modeSelect.value === "encrypt" ? { public_key: key } : { private_key: key };
  }
  return { p: Number($("#rsa-p").value), q: Number($("#rsa-q").value) };
}

function updateRunLabel() {
  $("#run-cipher").firstChild.textContent = `Run ${modeSelect.value === "encrypt" ? "encryption" : "decryption"} `;
}

cipherSelect.addEventListener("change", () => {
  rsaKeyPair = null;
  buildKeyConfig(cipherSelect.value);
});
modeSelect.addEventListener("change", () => {
  renderRSAKeyFields();
  updateRunLabel();
});
buildKeyConfig(cipherSelect.value);

$("#load-example").addEventListener("click", () => {
  const example = examples[cipherSelect.value];
  inputText.value = example.text;
  if (cipherSelect.value === "hill") {
    $("#matrix-size").value = "2";
    renderMatrix();
    keyConfig.querySelectorAll(".matrix-grid input").forEach((input, index) => {
      input.value = example.key.matrix.flat()[index];
    });
  } else if (cipherSelect.value === "caesar") $("#key-shift").value = example.key.shift;
  else if (cipherSelect.value === "columnar") {
    $("#key-keyword").value = example.key.key;
    $("#key-pad").value = example.key.pad_char;
  } else if (cipherSelect.value === "xor") $("#key-xor").value = example.key.key;
  else {
    $("#rsa-p").value = example.key.p;
    $("#rsa-q").value = example.key.q;
    rsaKeyPair = null;
    renderRSAKeyFields();
  }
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
  const button = keyConfig.querySelector("button");
  button.disabled = true;
  button.textContent = "Generating…";
  try {
    const result = await postJSON("/api/keys/rsa", { p: Number($("#rsa-p").value), q: Number($("#rsa-q").value) });
    if (!result.success) throw new Error(result.error);
    rsaKeyPair = result;
    renderRSAKeyFields();
    showTrace(result.trace || []);
  } catch (error) {
    $("#lab-error").textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "Generate keys";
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
    outputText.textContent = Array.isArray(result.output) ? result.output.join(", ") : result.output;
    outputText.classList.remove("placeholder");
    showTrace(result.trace);
  } catch (error) {
    $("#lab-error").textContent = error.message;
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
    setTimeout(() => { $("#copy-output").textContent = "Copy"; }, 1200);
  } catch {
    $("#lab-error").textContent = "Clipboard access was unavailable. Select and copy the output manually.";
  }
});
$("#swap-output").addEventListener("click", () => {
  if (outputText.classList.contains("placeholder")) return;
  inputText.value = outputText.textContent;
  modeSelect.value = modeSelect.value === "encrypt" ? "decrypt" : "encrypt";
  modeSelect.dispatchEvent(new Event("change"));
});

function showTrace(steps) {
  clearInterval(traceTimer);
  traceList.replaceChildren();
  $("#play-trace").disabled = !steps.length;
  $("#show-all").disabled = !steps.length;
  if (!steps.length) {
    traceList.append(h("p", { className: "empty-note" }, "No trace steps are available."));
    return;
  }
  steps.forEach((step, index) => {
    const item = h("article", { className: "trace-step" });
    item.style.animationDelay = `${Math.min(index * 45, 600)}ms`;
    item.append(h("span", { className: "trace-number" }, String(step.step)));
    const copy = h("div", { className: "trace-copy" });
    copy.append(h("strong", {}, step.title), h("p", {}, step.detail));
    item.append(copy);
    traceList.append(item);
  });
  $("#show-all").click();
}
$("#show-all").addEventListener("click", () => {
  clearInterval(traceTimer);
  traceList.querySelectorAll(".trace-step").forEach((step) => {
    step.style.animation = "";
    step.style.animationDelay = "";
    step.classList.add("visible");
  });
});
$("#play-trace").addEventListener("click", () => {
  clearInterval(traceTimer);
  const steps = Array.from(traceList.querySelectorAll(".trace-step"));
  steps.forEach((step) => {
    step.style.animation = "none";
    step.style.animationDelay = "0ms";
    step.classList.remove("visible");
  });
  void traceList.offsetWidth;
  let index = 0;
  traceTimer = setInterval(() => {
    if (index >= steps.length) return clearInterval(traceTimer);
    const step = steps[index++];
    step.style.animation = "trace-in .28s ease both";
    step.classList.add("visible");
  }, 450);
});

document.querySelectorAll(".mode-tab").forEach((button, index) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".mode-tab").forEach((tab) => tab.classList.toggle("active", tab === button));
    document.querySelectorAll(".mode-panel").forEach((panel) => {
      const active = panel.id === `${button.dataset.mode}-panel`;
      panel.hidden = !active;
      panel.classList.toggle("active", active);
    });
    $(".tab-indicator").style.transform = `translateX(${index === 0 ? 0 : 151}px)`;
    if (button.dataset.mode === "quest") startQuest();
  });
});
$("#open-lab").addEventListener("click", () => document.querySelector('[data-mode="lab"]').click());

function renderChallenge(challenge, state = {}) {
  activeChallenge = challenge;
  isBonus = Boolean(challenge.bonus);
  $("#mission-type").textContent = `${challenge.cipher_type.toUpperCase()} CIPHER`;
  $("#mission-title").textContent = challenge.title;
  $("#mission-briefing").textContent = challenge.briefing;
  $("#intercepted-text").textContent = challenge.ciphertext_display;
  $("#key-clue").textContent = challenge.key_clue;
  $("#mission-index").textContent = isBonus ? "BONUS INTERCEPT" : `MISSION ${String(challenge.level).padStart(2, "0")}`;
  $("#level-label").textContent = isBonus ? "BONUS CHALLENGE" : `MISSION ${String(challenge.level).padStart(2, "0")} / ${challenge.total_levels}`;
  $("#progress-value").textContent = isBonus ? "BONUS" : `${Math.round((challenge.level / challenge.total_levels) * 100)}%`;
  $("#progress-fill").style.width = isBonus ? "100%" : `${(challenge.level / challenge.total_levels) * 100}%`;
  $("#score-value").textContent = String(state.score ?? challenge.score ?? 0).padStart(3, "0");
  $("#streak-value").innerHTML = `${String(state.streak ?? challenge.streak ?? 0).padStart(2, "0")} <small>in a row</small>`;
  $("#hints-remaining").textContent = `${challenge.hints_remaining} left`;
  $("#hint-history").replaceChildren();
  $("#quest-answer").value = "";
  $("#quest-feedback").textContent = "";
  $("#quest-feedback").className = "quest-feedback";
  $("#request-hint").disabled = challenge.solved || challenge.hints_remaining === 0;
  $("#verify-answer").disabled = challenge.solved;
  $("#next-mission").hidden = !challenge.solved || isBonus;
  $("#solution-button").hidden = !challenge.solved;
  $("#bonus-challenge").hidden = isBonus;
  $("#return-campaign").hidden = !isBonus;
  $("#quest-content").hidden = false;
  $("#level-dots").replaceChildren();
  for (let i = 0; i < challenge.total_levels; i += 1) {
    $("#level-dots").append(h("span", { className: `level-dot ${!isBonus && i < challenge.level ? "done" : ""}` }));
  }
  if (challenge.solved) showFeedback("Mission already solved. Review the trace or continue.", false);
}

async function startQuest() {
  try {
    const response = await fetch(`/api/quest/start?player_id=${encodeURIComponent(questPlayerId)}`);
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Could not load quest.");
    renderChallenge(result.challenge, result);
  } catch (error) {
    showFeedback(error.message, true);
  }
}

function showFeedback(message, isError) {
  const feedback = $("#quest-feedback");
  feedback.textContent = message;
  feedback.className = `quest-feedback pop${isError ? " error" : ""}`;
}

$("#request-hint").addEventListener("click", async () => {
  try {
    const endpoint = isBonus ? "/api/quest/bonus/hint" : "/api/quest/hint";
    const result = await postJSON(endpoint, { player_id: questPlayerId });
    const item = h("div", { className: "hint-item" });
    item.append(h("span", {}, `HINT ${result.tier} · −${result.penalty} POINTS`), h("div", {}, result.hint));
    $("#hint-history").append(item);
    $("#hints-remaining").textContent = `${result.hints_remaining} left`;
    $("#request-hint").disabled = result.hints_remaining === 0;
  } catch (error) {
    showFeedback(error.message, true);
  }
});

async function verifyAnswer() {
  try {
    const endpoint = isBonus ? "/api/quest/bonus/verify" : "/api/quest/verify";
    const result = await postJSON(endpoint, { player_id: questPlayerId, answer: $("#quest-answer").value });
    $("#score-value").textContent = String(result.score).padStart(3, "0");
    $("#streak-value").innerHTML = `${String(result.streak).padStart(2, "0")} <small>in a row</small>`;
    if (result.correct) {
      showFeedback(result.already_solved ? "Already verified." : `Correct. +${result.points_awarded} points.`, false);
      $(".mission-card").classList.remove("wrong-answer");
      $("#request-hint").disabled = true;
      $("#verify-answer").disabled = true;
      $("#next-mission").hidden = isBonus;
      $("#solution-button").hidden = false;
    } else {
      showFeedback("Not quite. Recheck the key clue or request a hint.", true);
      const card = $(".mission-card");
      card.classList.remove("wrong-answer");
      void card.offsetWidth;
      card.classList.add("wrong-answer");
      if (result.streak === 0) $("#streak-value").innerHTML = '00 <small>in a row</small>';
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
      $("#mission-title").textContent = "All five missions complete";
      $("#mission-briefing").textContent = "You have decoded every transmission. Try a bonus intercept or restart your training.";
      $("#intercepted-text").textContent = "FIELD OPERATIONS COMPLETE";
      $("#key-clue").textContent = "Outstanding work, analyst.";
      $("#next-mission").hidden = true;
      $("#verify-answer").disabled = true;
      $("#request-hint").disabled = true;
      return;
    }
    renderChallenge(result.challenge, result);
  } catch (error) {
    showFeedback(error.message, true);
  }
});

$("#bonus-challenge").addEventListener("click", async () => {
  try {
    renderChallenge(await postJSON("/api/quest/bonus", { player_id: questPlayerId }));
  } catch (error) {
    showFeedback(error.message, true);
  }
});
$("#return-campaign").addEventListener("click", async () => {
  try {
    const response = await fetch(`/api/quest/campaign?player_id=${encodeURIComponent(questPlayerId)}`);
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Could not return to the campaign.");
    renderChallenge(result.challenge, result);
  } catch (error) {
    showFeedback(error.message, true);
  }
});
$("#reset-quest").addEventListener("click", async () => {
  if (!confirm("Restart the quest and reset your score?")) return;
  try {
    const result = await postJSON("/api/quest/reset", { player_id: questPlayerId });
    renderChallenge(result.challenge, result);
  } catch (error) {
    showFeedback(error.message, true);
  }
});

$("#solution-button").addEventListener("click", async () => {
  try {
    let response;
    if (isBonus) {
      response = await fetch(`/api/quest/bonus/solution?player_id=${encodeURIComponent(questPlayerId)}`);
    } else {
      response = await fetch(`/api/quest/solution?player_id=${encodeURIComponent(questPlayerId)}`);
    }
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Could not load the solution trace.");
    $("#solution-output").textContent = `Recovered plaintext: ${result.output}`;
    const list = $("#solution-trace");
    list.replaceChildren();
    result.trace.forEach((step, index) => {
      const item = h("article", { className: "trace-step visible" });
      item.style.animationDelay = `${Math.min(index * 35, 500)}ms`;
      item.append(h("span", { className: "trace-number" }, String(step.step)));
      const copy = h("div", { className: "trace-copy" });
      copy.append(h("strong", {}, step.title), h("p", {}, step.detail));
      item.append(copy);
      list.append(item);
    });
    $("#solution-dialog").showModal();
  } catch (error) {
    showFeedback(error.message, true);
  }
});
$("#close-dialog").addEventListener("click", () => $("#solution-dialog").close());
$("#solution-dialog").addEventListener("click", (event) => {
  if (event.target === $("#solution-dialog")) $("#solution-dialog").close();
});
