/* ClimateShield AI - all 7 features, real data via /api */

const API = (window.API_URL !== undefined) ? window.API_URL : "/api";

const $ = id => document.getElementById(id);

// "2026-12-15T22:45" -> "15 Dec, 10:45 pm" (browser locale)
function fmtStamp(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (isNaN(d)) return iso;
  return d.toLocaleString(undefined, { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
}

function bindSlider(id, out) {
  const el = $(id), label = $(out);
  const u = () => label.textContent = el.value;
  el.addEventListener("input", u); u();
}

/* The read-only strip shows LIVE-FETCHED numbers only.
   What-if slider moves must never overwrite it. */
function setLiveReadout(temp, hum, rain, wind) {
  const set = (id, v) => { const el = $("ro-" + id); if (el && v !== undefined && v !== null) el.textContent = v; };
  set("temp", temp); set("hum", hum); set("rain", rain); set("wind", wind);
}

function syncLabels() {
  ["temp|v-temp","hum|v-hum","rain|v-rain","wind|v-wind","co2|v-co2"].forEach(s => {
    const [id, out] = s.split("|"), el = $(id), label = $(out);
    if (el && label) label.textContent = el.value;
  });
}

/* Auto-apply: touching a what-if slider re-runs the model by itself.
   Bound to "change" (fires on release), so programmatic fills do not loop. */
let simTimer = null;
function autoApply() {
  syncLabels();
  clearTimeout(simTimer);
  simTimer = setTimeout(() => runPrediction(), 400);
}

function currentInputs() {
  return {
    temperature: parseFloat($("temp").value),
    humidity: parseFloat($("hum").value),
    rainfall: parseFloat($("rain").value),
    co2_level: parseFloat($("co2").value),
    wind_speed: parseFloat($("wind").value),
    season: $("season").value,
    region: $("region").value,
    city: $("city").value,
    whatif: true,
  };
}

/* Feature 1: live weather */
async function fetchWeather() {
  $("fetchStatus").textContent = "Fetching real weather…";
  $("fetchBtn").disabled = true;
  try {
    const city = $("city").value;
    const r = await fetch(`${API}/weather?city=${encodeURIComponent(city)}`);
    const d = await r.json();
    if (!r.ok) throw new Error(d.error || "Failed");
    $("temp").value = d.temperature; $("hum").value = d.humidity;
    $("rain").value = d.rainfall; $("wind").value = d.wind_speed;
    $("co2").value = d.co2_level;
    $("season").value = d.season; $("region").value = d.region;
    ["temp|v-temp","hum|v-hum","rain|v-rain","wind|v-wind","co2|v-co2"].forEach(s => {
      const [a,b] = s.split("|");
      const el = $(a); el.dispatchEvent(new Event("input", {bubbles:true}));
    });
    setLiveReadout(d.temperature, d.humidity, d.rainfall, d.wind_speed);
    $("fetchStatus").textContent = `✓ Live · ${fmtStamp(d.observed_at)} · ${d.source}`;
    if ($("staleWarn")) $("staleWarn").hidden = true;
    showMapWeather(city, d);
    renderForecast(city, d);
    return d;
  } catch (e) {
    $("fetchStatus").textContent = "Live weather unavailable: " + e.message;
    if ($("staleWarn")) {
      $("staleWarn").hidden = false;
      $("staleWarn").textContent = "STALE DATA — live weather unavailable. Do not treat the displayed values as current.";
    }
    return null;
  } finally { $("fetchBtn").disabled = false; }
}

function showMapWeather(city, d) {
  const box = $("mapWeather");
  if (!box) return;
  box.innerHTML = `
    <div>Temp<b>${d.temperature}°C</b></div><div>Humidity<b>${d.humidity}%</b></div>
    <div>Rain<b>${d.rainfall}mm</b></div><div>Wind<b>${d.wind_speed}km/h</b></div>
    <div class="src">${d.source} · observed ${fmtStamp(d.observed_at)}</div>`;
  if ($("mapCityTitle")) $("mapCityTitle").textContent = city;
  if ($("mapInfo")) $("mapInfo").textContent = `Observed ${fmtStamp(d.observed_at)} · ${d.source}`;
}

/* Future weather: rule-based risk from Open-Meteo forecast variables.
   This is a forecast signal, not a claim about measured disaster outcomes. */
function renderForecast(city, d) {
  const box = $("forecastBox");
  if (!box) return;
  const hours = d.hourly_forecast || [], days = d.daily_forecast || [];
  if (!hours.length && !days.length) { box.hidden = true; return; }
  box.hidden = false;
  // "2026-12-16T02:00" -> "12-16 · 02:00"; "2026-12-16" -> "12-16"
  const when = t => t.includes("T") ? t.slice(5).replace("T", " · ") : t.slice(5);
  const cell = r => `<div class="forecast-item ${riskClass(r.risk)}">
    <b>${r.label}</b><span>${when(r.time)}</span>
    <span>${r.temperature}°C · ${r.humidity}% RH</span>
    <span>${r.rainfall} mm rain · ${r.wind_speed} km/h</span>
    <span class="season">${r.season}</span>
    <span class="badge-risk ${riskClass(r.risk)}">${r.risk}</span></div>`;
  $("forecastGrid").innerHTML =
    `<h4>HOURLY · ${city}</h4><div class="forecast-row">${hours.map(cell).join("")}</div>` +
    `<h4>NEXT 7 DAYS · ${city}</h4><div class="forecast-row">${days.map(cell).join("")}</div>`;
  $("forecastNote").textContent =
    `Source: Open-Meteo forecast · loaded ${new Date().toLocaleTimeString()} · risk from the documented threshold rule on forecast weather — a forecast signal, not a disaster prediction. Historical 2022–2025 data is used for training only.`;
}

async function autoLoad() {
  // Automatic first view: real weather, then a prediction. No typing needed.
  const d = await fetchWeather();
  if (d) { await runPrediction(); return; }
  // No live data: show an honest empty state instead of predicting from defaults.
  const idle = $("idle");
  if (idle) {
    idle.hidden = false;
    idle.innerHTML = '<div class="pulse">◎</div><p>Live weather is unavailable right now.</p>'
      + '<small>Press “Refresh live weather” to retry. No prediction is shown from stale values.</small>';
  }
  $("out").hidden = true;
}

/* Features 3,4,5,6: prediction + explainability + actions + what-if + alert */
async function runPrediction(e) {
  if (e) e.preventDefault();
  $("err").textContent = "";
  $("run").textContent = "Analyzing…"; $("run").disabled = true;
  try {
    const r = await fetch(`${API}/predict`, {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify(currentInputs()),
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.error || "Request failed");
    showResult(d);
  } catch (e) {
    $("err").textContent = "API unreachable: " + e.message;
  } finally { $("run").textContent = "↻ Re-run prediction"; $("run").disabled = false; }
}

function riskClass(r) { return r === "high" ? "high" : r === "medium" ? "medium" : "low"; }

function showResult(d) {
  window.__csResult = d;
  $("idle").hidden = true; $("out").hidden = false;
  const c = riskClass(d.risk);
  const rk = $("risk");
  rk.textContent = d.risk.toUpperCase() + " RISK";
  rk.className = "risk " + c;
  $("conf").textContent = Math.round(d.confidence * 100) + "%";

  // Animated gauge sweep (0-100 risk severity from the API, separate from confidence)
  const probs = d.probabilities || {};
  const score = (d.risk_score != null) ? Math.round(d.risk_score)
    : (probs.low != null && probs.medium != null && probs.high != null)
      ? Math.round(probs.low * 10 + probs.medium * 50 + probs.high * 90)
      : ({ low: 10, medium: 50, high: 90 }[c] || 10);
  const gf = $("gaugeFill"), gn = $("gaugeNum");
  gf.className.baseVal = "gauge-fill " + c;
  requestAnimationFrame(() => { gf.style.strokeDashoffset = String(251 - (251 * score / 100)); });
  let n = 0; const target = score;
  const tick = () => { n += Math.max(1, Math.ceil(target / 35)); if (n >= target) { gn.textContent = target; } else { gn.textContent = n; requestAnimationFrame(tick); } };
  gn.textContent = "0"; requestAnimationFrame(tick);

  // Why-this-risk sentence
  $("reasonText").textContent = d.reason || "Based on the model's analysis of all seven indicators.";

  const colors = {low:"#3ddc97", medium:"#f5b942", high:"#ff5a6e"};
  const order = ["low","medium","high"];
  $("bars").innerHTML = order.map(k => `
    <div><span>${k}</span><div class="track"><div class="fill" style="width:0%;background:${colors[k]}"></div></div><span>${Math.round(d.probabilities[k]*100)}%</span></div>`).join("");
  requestAnimationFrame(() => document.querySelectorAll("#bars .fill").forEach((el,i) =>
    el.style.width = (d.probabilities[order[i]]*100) + "%"));

  $("advice").textContent = {
    low:"Stable conditions. Routine monitoring is sufficient.",
    medium:"Elevated conditions. Prepare alternate suppliers and buffer stock.",
    high:"Severe conditions. Activate contingency plan, reroute and increase stock.",
  }[d.risk];

  $("shareRow").hidden = false;
  saveHistory(d);

  // Feature 6: early warning alert
  const a = d.alert, box = $("alertBox");
  box.className = "alert " + c;
  box.innerHTML = `<span>${c === "high" ? "🚨" : c === "medium" ? "⚠️" : "✅"}</span><span><b>${a.level.toUpperCase()} RISK ALERT</b> — ${a.message}${a.city ? " (" + a.city + ")" : ""}</span>`;

  // Feature 4: supply chain actions
  $("actionsBox").hidden = false;
  $("actionGrid").innerHTML = d.actions.map((a,i) =>
    `<div><b>${String(i+1).padStart(2,"0")}</b>${a}</div>`).join("");

  // Feature 3: explainable AI
  $("explainBox").hidden = false;
  $("factorGrid").innerHTML = d.explanation.map(f => {
    const icon = f.status === "high" ? "🔴" : f.status === "low" ? "🔵" : "⚪";
    return `<div><b>${icon} ${f.feature}</b>${f.value}${typeof f.value === "number" ? "" : ""}
      <div class="bar"><i style="width:${f.importance}%"></i></div>
      <small>${f.importance}% importance · ${f.status}</small></div>`;
  }).join("");

  // Feature 5: what-if simulator
  if (d.whatif) {
    $("whatifBox").hidden = false;
    $("scenarioGrid").innerHTML = d.whatif.map(s => `
      <div class="${s.risk === "high" ? "hi" : ""}"><b>${s.temperature}°C</b>
      ${s.risk.toUpperCase()} risk<br><small>P(high) = ${Math.round(s.high_prob*100)}%</small></div>`).join("");
  }
}

async function getJSON(url, tries = 2) {
  let last;
  for (let i = 0; i < tries; i++) {
    try {
      const r = await fetch(url);
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || ("HTTP " + r.status));
      return d;
    } catch (e) {
      last = e;
      if (i < tries - 1) await new Promise(res => setTimeout(res, 2500));
    }
  }
  throw last;
}

/* One shared request for map + board, reused for 60s, so the page does not
   fetch the same 10-city board twice on first load. */
let boardCache = { key: "", data: null, at: 0 };
let boardPending = null;
async function fetchBoard(force = false) {
  const key = scenario;
  if (!force && boardCache.key === key && Date.now() - boardCache.at < 60000) return boardCache.data;
  // If the map already asked for this scenario, share that request.
  if (!force && boardPending && boardPending.key === key) return boardPending.promise;
  const promise = getJSON(`${API}/riskboard?scenario=${key}`).then(d => {
    boardCache = { key, data: d, at: Date.now() };
    return d;
  }).finally(() => { if (boardPending && boardPending.promise === promise) boardPending = null; });
  boardPending = { key, promise };
  return promise;
}

/* Feature 2: interactive India map - risk-coloured, annotated */
let mapRisk = {};
let scenario = "current";
async function loadMap() {
  try {
    const d = await getJSON(`${API}/cities`);
    let board = null;
    try { board = await fetchBoard(); } catch (e) { board = null; }
    mapRisk = {};
    if (board) (board.cities || []).forEach(c => mapRisk[c.city] = c);
    const g = $("markers");
    g.innerHTML = d.cities.map(c => {
      const row = mapRisk[c.name];
      const rk = row ? row.risk : "unknown";
      const tmp = row ? Math.round(row.temperature) : null;
      const colour = rk === "low" ? "#3ddc97" : rk === "medium" ? "#f5b942" : rk === "high" ? "#ff5a6e" : "#9aa6b2";
      return `<g class="city-marker" data-city="${c.name}" style="cursor:pointer">
        <circle class="pulse" cx="${c.x}" cy="${c.y}" r="1.5" stroke="${colour}"/>
        <circle class="marker ${rk}" cx="${c.x}" cy="${c.y}" r="2.1"/>
        <text class="marker-label" x="${c.x+2.8}" y="${c.y-0.5}">${c.name}</text>
        <text class="marker-temp" x="${c.x+2.8}" y="${c.y+1.7}">${tmp === null ? "—" : tmp + "°C · " + rk.toUpperCase()}</text>
      </g>`;
    }).join("");
    g.querySelectorAll(".city-marker").forEach(el => el.addEventListener("click", () => selectCity(el.dataset.city)));
    if (!board) $("mapInfo").textContent = "Live risk colours unavailable right now — pick a city to load its weather.";
    if ($("scNote")) $("scNote").textContent = scenario === "stress"
      ? "STRESS TEST — real weather +12°C and 6× rainfall. This is a scenario, not a current observation."
      : "Showing real current conditions from Open-Meteo.";
  } catch(e) { $("mapInfo").textContent = "Map data unavailable."; }
}

async function selectCity(city) {
  document.querySelectorAll(".marker").forEach(m => m.classList.remove("active"));
  const el = document.querySelector(`.city-marker[data-city="${city}"] .marker`);
  if (el) el.classList.add("active");
  $("mapCityTitle").textContent = city;
  $("mapInfo").textContent = "Loading real weather…";
  try {
    const r = await fetch(`${API}/weather?city=${encodeURIComponent(city)}`), d = await r.json();
    if (!r.ok) throw new Error(d.error);
    $("mapInfo").textContent = `Observed ${fmtStamp(d.observed_at)} · ${d.source}`;
    if ($("staleWarn")) $("staleWarn").hidden = true;
    $("mapWeather").innerHTML = `
      <div>Temp<b>${d.temperature}°C</b></div><div>Humidity<b>${d.humidity}%</b></div>
      <div>Rain<b>${d.rainfall}mm</b></div><div>Wind<b>${d.wind_speed}km/h</b></div>
      <div class="src">${d.source} · observed ${fmtStamp(d.observed_at)}</div>`;
    renderForecast(city, d);
    $("city").value = city;
    const fill = () => {
      $("temp").value=d.temperature; $("hum").value=d.humidity; $("rain").value=d.rainfall;
      $("wind").value=d.wind_speed; $("co2").value=d.co2_level;
      $("season").value=d.season; $("region").value=d.region;
      ["temp|v-temp","hum|v-hum","rain|v-rain","wind|v-wind","co2|v-co2"].forEach(s=>{
        const [a,b]=s.split("|"); $(a).dispatchEvent(new Event("input",{bubbles:true}));});
    };
    fill();
    runPrediction();
    $("mapPredict").onclick = () => { fill(); runPrediction(); };
  } catch(e) {
    $("mapInfo").textContent = "Live weather unavailable for this city.";
    if ($("staleWarn")) {
      $("staleWarn").hidden = false;
      $("staleWarn").textContent = "STALE DATA — live weather unavailable for this city.";
    }
  }
}

/* Feature 9: shareable link + history + export */
function saveHistory(d) {
  try {
    const list = JSON.parse(localStorage.getItem("cs_history") || "[]");
    list.unshift({ time: new Date().toLocaleTimeString(), risk: d.risk,
      city: currentInputs().city, conf: d.confidence });
    localStorage.setItem("cs_history", JSON.stringify(list.slice(0,5)));
    renderHistory();
  } catch(e) {}
}

function renderHistory() {
  try {
    const list = JSON.parse(localStorage.getItem("cs_history") || "[]");
    if (!list.length) { $("historyList").innerHTML = '<p class="muted">No predictions yet — run one above.</p>'; return; }
    $("historyList").innerHTML = list.map(h => `
      <div class="history-item"><span>${h.time} · ${h.city}</span>
        <span><b class="${riskClass(h.risk)}" style="color:inherit">${h.risk.toUpperCase()}</b> · ${Math.round(h.conf*100)}%</span></div>`).join("");
  } catch(e) {}
}

function shareLink() {
  const v = currentInputs(), p = new URLSearchParams();
  ["temperature","humidity","rainfall","co2_level","wind_speed"].forEach(k => p.set(k, v[k]));
  p.set("season", v.season); p.set("region", v.region); p.set("city", v.city);
  const url = location.origin + location.pathname + "?" + p.toString();
  navigator.clipboard.writeText(url).then(() => {
    $("shareMsg").textContent = "✓ Link copied — open it to see this exact prediction.";
  }).catch(() => { $("shareMsg").textContent = "Copy failed: " + url; });
}

function exportCSV() {
  const v = currentInputs();
  let csv = "type,key,value,risk,confidence\n";
  ["temperature","humidity","rainfall","co2_level","wind_speed","season","region"].forEach(k =>
    csv += `input,${k},${v[k]},,\n`);
  csv += `result,risk,${$("risk").textContent},${$("risk").textContent},${$("conf").textContent}\n`;
  const rows = [...document.querySelectorAll("#scenarioGrid>div")];
  rows.forEach(r => csv += `whatif,${r.innerText.replace(/\n/g," ")},,,\n`);
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([csv], {type:"text/csv"}));
  a.download = "climateshield_prediction.csv"; a.click();
  $("shareMsg").textContent = "✓ CSV downloaded.";
}

function applyUrlParams() {
  const p = new URLSearchParams(location.search);
  if (!p.has("temperature")) return;
  // Shared links use readable keys; the sliders use short ids.
  const fields = { temperature: "temp", humidity: "hum", rainfall: "rain", wind_speed: "wind" };
  Object.entries(fields).forEach(([key, id]) => {
    if (p.has(key)) { const el = $(id); if (el) el.value = p.get(key); }
  });
  // CO2 is a fixed annual mean; shared links never override it.
  if ($("co2")) $("co2").value = "424.61";
  ["season","region","city"].forEach(k => {
    if (p.has(k)) { const el = $(k); if (el) el.value = p.get(k); }
  });
  ["temp|v-temp","hum|v-hum","rain|v-rain","wind|v-wind","co2|v-co2"].forEach(s => {
    const [a,b]=s.split("|"); const el=$(a); if(el) el.dispatchEvent(new Event("input",{bubbles:true}));
  });
  // These numbers came from the link, not from live weather. Say so.
  if ($("autoHead")) {
    $("autoHead").textContent = "🔗 Shared-link values — not live weather";
    $("autoHead").style.color = "var(--gold)";
  }
  setLiveReadout($("temp").value, $("hum").value, $("rain").value, $("wind").value);
  if ($("simDetails")) $("simDetails").open = true;
  setTimeout(runPrediction, 400);
}

/* Feature 8: Live Risk Board */
async function loadBoard(force = false) {
  $("boardGrid").innerHTML = '<p class="muted">Loading live risk for all cities…</p>';
  try {
    const d = await fetchBoard(force === true);
    $("boardTime").textContent = `Updated ${new Date().toLocaleTimeString()} · ${d.source}`;
    $("boardGrid").innerHTML = d.cities.map(c => `
      <div class="board-card" data-city="${c.city}">
        <div class="city">${c.city}</div>
        <div class="wx">${c.temperature}°C · ${c.humidity}% · ${c.rainfall}mm</div>
        <span class="badge-risk ${c.risk}">${c.risk}</span>
        <div class="wx">${Math.round(c.confidence*100)}% confidence</div>
        <div class="wx">${c.source || "Open-Meteo live"} · ${fmtStamp(c.observed_at)}</div>
      </div>`).join("");
    // Animated leaderboard (highest confidence first)
    $("leaderboard").innerHTML = d.cities.map((c, i) => `
      <div class="leader-row">
        <span class="leader-rank">${String(i+1).padStart(2,'0')}</span>
        <span class="leader-name">${c.city}</span>
        <div class="leader-bar"><i class="${c.risk}" data-w="${Math.round(c.confidence*100)}"></i></div>
        <span class="leader-val">${Math.round(c.confidence*100)}</span>
      </div>`).join("");
    requestAnimationFrame(() => document.querySelectorAll("#leaderboard .leader-bar i").forEach(el =>
      el.style.width = el.dataset.w + "%"));
    $("boardGrid").querySelectorAll(".board-card").forEach(el =>
      el.addEventListener("click", () => { selectCity(el.dataset.city);
        document.getElementById("predict").scrollIntoView({behavior:"smooth"}); }));
  } catch(e) { $("boardGrid").innerHTML = '<p class="muted">Board unavailable: '+e.message+'</p>'; }
}

/* Feature 10: accuracy breakdown */
async function loadAccuracy() {
  try {
    const r = await fetch(`${API}/metrics`), d = await r.json();
    if (!r.ok) throw new Error(d.error);
    $("accBig").textContent = (() => {
      const pct = d.accuracy * 100;
      return (Math.abs(pct - Math.round(pct)) < 0.005 ? Math.round(pct) : pct.toFixed(2)) + "%";
    })();
    $("accDetail").textContent = `Rule fidelity on ${d.test_records.toLocaleString("en-US")} held-out real records.`;
    $("accClasses").innerHTML = d.per_class.map(c => `
      <div class="acc-row"><span>${c.class}</span><div class="track"><div class="fill" style="width:${c.f1*100}%;background:var(--gold)"></div></div><span>F1 ${(c.f1*100).toFixed(1)}%</span></div>`).join("");
  } catch(e) { $("accBig").textContent = "—"; $("accDetail").textContent = "Metrics unavailable."; }
}

/* Professional PDF report export - handled in pdf_report.js */
function exportPDF() {
  if (typeof window.exportClimateReport === "function") {
    window.exportClimateReport();
  } else {
    $("shareMsg").textContent = "PDF module still loading - try again shortly.";
  }
}

/* Proof of real data */
async function loadProof() {
  try {
    const r = await fetch(`${API}/sample`), d = await r.json();
    if (!r.ok) throw new Error(d.error);
    $("proofMeta").textContent = `${d.total_records.toLocaleString()} real records · ${d.cities} cities · ${d.date_range[0]} to ${d.date_range[1]} · 2 sources: Open-Meteo + Kaggle (both CC BY 4.0)`;
    $("sampleRows").innerHTML = d.sample.map(s => `
      <div class="row"><span>${s.date}</span> ${s.City || s.city} | ${s.temperature}°C | ${s.humidity}% | ${s.rainfall}mm | ${s.wind_speed}km/h | <b>${s.climate_risk}</b> <span>[${s.source}]</span></div>`).join("");
  } catch(e) { $("proofMeta").textContent = "Data proof unavailable."; }
}

/* Feature 7: historical trend dashboard */
async function loadTrends() {
  const city = $("trendCity").value;
  $("trendChart").innerHTML = '<p class="muted">Loading real data…</p>';
  try {
    const r = await fetch(`${API}/trends?city=${encodeURIComponent(city)}`), d = await r.json();
    if (!r.ok) throw new Error(d.error);
    const months = ["J","F","M","A","M","J","J","A","S","O","N","D"];
    const maxT = Math.max(...d.months.map(m=>m.temp), 1);
    $("trendChart").innerHTML = d.months.map((m,i) => `
      <div class="col">
        <span class="val">${m.temp}°</span>
        <div class="bar-temp" style="height:${(m.temp/maxT)*80}%"></div>
        <span class="lbl">${months[i]}</span>
      </div>`).join("");
  } catch(e) { $("trendChart").innerHTML = '<p class="muted">Trend data unavailable.</p>'; }
}

function animateCounters() {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Whole numbers use thousand separators (18,270), so the final value is readable.
  const fmt = (v, dec) => dec ? v.toFixed(dec) : Math.round(v).toLocaleString("en-US");
  document.querySelectorAll("[data-count]").forEach(el => {
    const t = parseFloat(el.dataset.count), dec = parseInt(el.dataset.dec || "0");
    if (reduce) { el.textContent = fmt(t, dec); return; }
    let s = null;
    const step = ts => {
      if (!s) s = ts;
      const p = Math.min((ts-s)/1300,1), e = 1-Math.pow(1-p,3);
      el.textContent = fmt(t*e, dec);
      if (p<1) requestAnimationFrame(step); else el.textContent = fmt(t, dec);
    };
    requestAnimationFrame(step);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  ["temp|v-temp","hum|v-hum","rain|v-rain","wind|v-wind","co2|v-co2"].forEach(s => {
    const [a,b]=s.split("|"); bindSlider(a,b); });
  $("form").addEventListener("submit", runPrediction);
  // What-if inputs apply themselves — no button press required.
  ["temp","hum","rain","wind"].forEach(id => $(id).addEventListener("change", autoApply));
  $("season").addEventListener("change", autoApply);
  $("region").addEventListener("change", autoApply);
  $("fetchBtn").addEventListener("click", () => fetchWeather().then(d => { if (d) runPrediction(); }));
  $("city").addEventListener("change", () => fetchWeather().then(d => { if (d) runPrediction(); }));
  // Before a map city is chosen, this button loads the dropdown city (Delhi by default).
  $("mapPredict").onclick = () => selectCity($("city").value || "Delhi");
  $("trendCity").addEventListener("change", loadTrends);
  $("shareBtn").addEventListener("click", shareLink);
  $("exportBtn").addEventListener("click", exportCSV);
  $("pdfBtn").addEventListener("click", exportPDF);
  $("boardRefresh").addEventListener("click", () => loadBoard(true));
  $("scCurrent").addEventListener("click", () => {
    scenario = "current";
    $("scCurrent").classList.add("active"); $("scStress").classList.remove("active");
    loadMap(); loadBoard();
  });
  $("scStress").addEventListener("click", () => {
    scenario = "stress";
    $("scStress").classList.add("active"); $("scCurrent").classList.remove("active");
    loadMap(); loadBoard();
  });
  animateCounters(); loadMap(); loadTrends(); loadBoard(); loadAccuracy(); loadProof(); renderHistory();
  // Default path is automatic: real weather + prediction, no typing. Shared links keep their exact inputs.
  if (new URLSearchParams(location.search).has("temperature")) applyUrlParams();
  else autoLoad();
  setInterval(() => loadBoard(true), 60000);
});
