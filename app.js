/* ClimateShield AI - all 7 features, real data via /api */

const API = (window.API_URL !== undefined) ? window.API_URL : "/api";

const $ = id => document.getElementById(id);

function bindSlider(id, out) {
  const el = $(id), label = $(out);
  const u = () => label.textContent = el.value;
  el.addEventListener("input", u); u();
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
    $("fetchStatus").textContent = `✓ Live from ${d.source} · ${d.observed_at}`;
    showMapWeather(city, d);
  } catch (e) {
    $("fetchStatus").textContent = "Live weather unavailable: " + e.message;
  } finally { $("fetchBtn").disabled = false; }
}

function showMapWeather(city, d) {
  const box = $("mapWeather");
  if (!box) return;
  box.innerHTML = `
    <div>Temp<b>${d.temperature}°C</b></div><div>Humidity<b>${d.humidity}%</b></div>
    <div>Rain<b>${d.rainfall}mm</b></div><div>Wind<b>${d.wind_speed}km/h</b></div>`;
  if ($("mapCityTitle")) $("mapCityTitle").textContent = city;
  if ($("mapInfo")) $("mapInfo").textContent = `Observed ${d.observed_at} · ${d.source}`;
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
  } finally { $("run").textContent = "Analyze →"; $("run").disabled = false; }
}

function riskClass(r) { return r === "high" ? "high" : r === "medium" ? "medium" : "low"; }

function showResult(d) {
  $("idle").hidden = true; $("out").hidden = false;
  const c = riskClass(d.risk);
  const rk = $("risk");
  rk.textContent = d.risk.toUpperCase() + " RISK";
  rk.className = "risk " + c;
  $("conf").textContent = Math.round(d.confidence * 100) + "%";

  // Animated gauge sweep
  const score = d.risk_score != null ? d.risk_score : Math.round(d.confidence * 100);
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

/* Feature 2: interactive India map - risk-coloured, annotated */
let mapRisk = {};
let scenario = "current";
async function loadMap() {
  try {
    const [cr, br] = await Promise.all([fetch(`${API}/cities`), fetch(`${API}/riskboard?scenario=${scenario}`)]);
    const d = await cr.json();
    try { const b = await br.json(); mapRisk = {}; (b.cities || []).forEach(c => mapRisk[c.city] = c); } catch(e) {}
    const g = $("markers");
    g.innerHTML = d.cities.map(c => {
      const rk = mapRisk[c.name] ? mapRisk[c.name].risk : "low";
      const tmp = mapRisk[c.name] ? Math.round(mapRisk[c.name].temperature) : "";
      return `<g class="city-marker" data-city="${c.name}" style="cursor:pointer">
        <circle class="pulse" cx="${c.x}" cy="${c.y}" r="1.5" stroke="${rk === "low" ? "#3ddc97" : rk === "medium" ? "#f5b942" : "#ff5a6e"}"/>
        <circle class="marker ${rk}" cx="${c.x}" cy="${c.y}" r="2.1"/>
        <text class="marker-label" x="${c.x+2.8}" y="${c.y-0.5}">${c.name}</text>
        <text class="marker-temp" x="${c.x+2.8}" y="${c.y+1.7}">${tmp}°C · ${rk.toUpperCase()}</text>
      </g>`;
    }).join("");
    g.querySelectorAll(".city-marker").forEach(el => el.addEventListener("click", () => selectCity(el.dataset.city)));
    if ($("scNote")) $("scNote").textContent = scenario === "stress"
      ? "STRESS TEST — real weather +12°C and 6× rainfall. This is a scenario, not a current observation."
      : "Showing real current conditions from Open-Meteo.";
    // marker colours are set by CSS classes; no extra attributes needed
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
    $("mapInfo").textContent = `Observed ${d.observed_at} · ${d.source}`;
    $("mapWeather").innerHTML = `
      <div>Temp<b>${d.temperature}°C</b></div><div>Humidity<b>${d.humidity}%</b></div>
      <div>Rain<b>${d.rainfall}mm</b></div><div>Wind<b>${d.wind_speed}km/h</b></div>`;
    $("city").value = city;
    $("mapPredict").onclick = () => {
      $("temp").value=d.temperature; $("hum").value=d.humidity; $("rain").value=d.rainfall;
      $("wind").value=d.wind_speed; $("season").value=d.season; $("region").value=d.region;
      ["temp|v-temp","hum|v-hum","rain|v-rain","wind|v-wind","co2|v-co2"].forEach(s=>{
        const [a,b]=s.split("|"); $(a).dispatchEvent(new Event("input",{bubbles:true}));});
      document.getElementById("predict").scrollIntoView({behavior:"smooth"});
      runPrediction();
    };
  } catch(e) { $("mapInfo").textContent = "Live weather unavailable for this city."; }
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
  ["temperature","humidity","rainfall","co2_level","wind_speed"].forEach(k => {
    if (p.has(k)) { const el = $(k); if (el) el.value = p.get(k); }
  });
  ["season","region","city"].forEach(k => {
    if (p.has(k)) { const el = $(k); if (el) el.value = p.get(k); }
  });
  ["temp|v-temp","hum|v-hum","rain|v-rain","wind|v-wind","co2|v-co2"].forEach(s => {
    const [a,b]=s.split("|"); const el=$(a); if(el) el.dispatchEvent(new Event("input",{bubbles:true}));
  });
  setTimeout(runPrediction, 400);
}

/* Feature 8: Live Risk Board */
async function loadBoard() {
  $("boardGrid").innerHTML = '<p class="muted">Loading live risk for all cities…</p>';
  try {
    const r = await fetch(`${API}/riskboard?scenario=${scenario}`), d = await r.json();
    if (!r.ok) throw new Error(d.error);
    $("boardTime").textContent = `Updated ${new Date().toLocaleTimeString()} · ${d.source}`;
    $("boardGrid").innerHTML = d.cities.map(c => `
      <div class="board-card" data-city="${c.city}">
        <div class="city">${c.city}</div>
        <div class="wx">${c.temperature}°C · ${c.humidity}% · ${c.rainfall}mm</div>
        <span class="badge-risk ${c.risk}">${c.risk}</span>
        <div class="wx">${Math.round(c.confidence*100)}% confidence</div>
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
    $("accBig").textContent = (d.accuracy*100).toFixed(2) + "%";
    $("accDetail").textContent = `Measured on ${d.test_records} held-out real records.`;
    $("accClasses").innerHTML = d.per_class.map(c => `
      <div class="acc-row"><span>${c.class}</span><div class="track"><div class="fill" style="width:${c.f1*100}%;background:var(--teal)"></div></div><span>F1 ${(c.f1*100).toFixed(1)}%</span></div>`).join("");
  } catch(e) { $("accBig").textContent = "—"; $("accDetail").textContent = "Metrics unavailable."; }
}

/* Professional PDF report export */
function exportPDF() {
  if (typeof jspdf === "undefined" || !jspdf.jsPDF) {
    $("shareMsg").textContent = "PDF library still loading - try again in a second.";
    return;
  }
  try {
    const { jsPDF } = jspdf;
    const doc = new jsPDF({ unit: "pt", format: "a4" });
    const W = 595;
    const v = currentInputs();
    const risk = ($("risk").textContent || "LOW RISK").replace(" RISK", "");
    const score = $("gaugeNum").textContent || "0";
    const reason = $("reasonText").textContent || "";
    const stamp = new Date().toLocaleString();

    // Header
    doc.setFillColor(12, 15, 20);
    doc.rect(0, 0, W, 130, "F");
    doc.setFillColor(245, 185, 66);
    doc.rect(0, 0, 6, 130, "F");
    doc.setFont("helvetica", "bold");
    doc.setFontSize(9);
    doc.setTextColor(245, 185, 66);
    doc.text("FIELD INTELLIGENCE  /  CLIMATE RISK REPORT", 30, 38);
    doc.setFontSize(22);
    doc.setTextColor(245, 241, 232);
    doc.text("ClimateShield AI", 30, 74);
    doc.setFont("helvetica", "normal");
    doc.setFontSize(9);
    doc.setTextColor(154, 166, 178);
    doc.text("AI-Powered Climate Risk Prediction & Supply Chain Early Warning", 30, 96);
    doc.text("Carbon Crunchers  |  Mohit Yogesh Hedau & Pranavi Udatha  |  " + stamp, 30, 112);

    // Risk summary
    doc.setFillColor(248, 241, 228);
    doc.rect(30, 150, W - 60, 100, "F");
    doc.setFont("helvetica", "bold");
    doc.setFontSize(10);
    doc.setTextColor(185, 132, 43);
    doc.text("PREDICTED RISK", 46, 174);
    doc.setFontSize(26);
    doc.setTextColor(12, 15, 20);
    doc.text(risk.toUpperCase(), 46, 208);
    doc.setFont("helvetica", "normal");
    doc.setFontSize(9);
    doc.setTextColor(90, 100, 110);
    doc.text("Risk score: " + score + "/100     Confidence: " + ($("conf").textContent || ""), 46, 230);

    // Inputs
    let y = 280;
    doc.setFont("helvetica", "bold");
    doc.setFontSize(12);
    doc.setTextColor(12, 15, 20);
    doc.text("Input Parameters", 30, y);
    y += 16;
    const params = [
      ["City", v.city], ["Temperature", v.temperature + " C"], ["Humidity", v.humidity + " %"],
      ["Rainfall", v.rainfall + " mm"], ["Wind speed", v.wind_speed + " km/h"],
      ["CO2 level", v.co2_level + " ppm"], ["Season", v.season], ["Region", v.region]
    ];
    doc.setFontSize(9);
    params.forEach((p, i) => {
      if (i % 2 === 0) { doc.setFillColor(248, 250, 252); doc.rect(30, y - 11, W - 60, 20, "F"); }
      doc.setFont("helvetica", "normal");
      doc.setTextColor(80, 90, 100);
      doc.text(String(p[0]), 42, y + 3);
      doc.setFont("helvetica", "bold");
      doc.setTextColor(12, 15, 20);
      doc.text(String(p[1]), 300, y + 3);
      y += 20;
    });

    // Why
    y += 16;
    doc.setFont("helvetica", "bold");
    doc.setFontSize(12);
    doc.setTextColor(12, 15, 20);
    doc.text("Why this risk?", 30, y);
    y += 18;
    doc.setFont("helvetica", "normal");
    doc.setFontSize(9);
    doc.setTextColor(80, 90, 100);
    doc.text(doc.splitTextToSize(reason || "Based on all seven environmental indicators.", W - 70), 42, y);
    y += 40;

    // Actions
    doc.setFont("helvetica", "bold");
    doc.setFontSize(12);
    doc.setTextColor(12, 15, 20);
    doc.text("Recommended supply-chain actions", 30, y);
    y += 18;
    doc.setFont("helvetica", "normal");
    doc.setFontSize(9);
    [...document.querySelectorAll("#actionGrid>div")].forEach((el, i) => {
      doc.setTextColor(185, 132, 43);
      doc.text(String(i + 1), 42, y);
      doc.setTextColor(80, 90, 100);
      doc.text(String(el.innerText.trim()).slice(0, 80), 68, y);
      y += 16;
    });

    // What-if
    y += 12;
    doc.setFont("helvetica", "bold");
    doc.setFontSize(12);
    doc.setTextColor(12, 15, 20);
    doc.text("What-if scenarios (temperature)", 30, y);
    y += 18;
    doc.setFont("helvetica", "normal");
    doc.setFontSize(9);
    [...document.querySelectorAll("#scenarioGrid>div")].forEach(el => {
      doc.setTextColor(80, 90, 100);
      doc.text(String(el.innerText).split("\n").join(" / ").slice(0, 90), 42, y);
      y += 15;
    });

    // Footer
    doc.setDrawColor(225, 225, 225);
    doc.line(30, 770, W - 30, 770);
    doc.setFont("helvetica", "normal");
    doc.setFontSize(7.5);
    doc.setTextColor(120, 130, 140);
    doc.text("Data: 18,270 real records - Open-Meteo (CC BY 4.0) + Kaggle Indian Climate Dataset (CC BY 4.0).", 30, 788);
    doc.text("Risk labels are transparent rules on real weather. No real-world disruption outcomes or carbon savings claimed.", 30, 800);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(185, 132, 43);
    doc.text("climateshield-ai-app.vercel.app", 30, 818);

    doc.save("ClimateShield_AI_Risk_Report.pdf");
    $("shareMsg").textContent = "PDF report downloaded successfully.";
  } catch (e) {
    $("shareMsg").textContent = "PDF generation failed: " + e.message;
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
  document.querySelectorAll("[data-count]").forEach(el => {
    const t = parseFloat(el.dataset.count), dec = parseInt(el.dataset.dec || "0");
    if (reduce) { el.textContent = t.toFixed(dec); return; }
    let s = null;
    const step = ts => {
      if (!s) s = ts;
      const p = Math.min((ts-s)/1300,1), e = 1-Math.pow(1-p,3);
      el.textContent = (t*e).toFixed(dec);
      if (p<1) requestAnimationFrame(step); else el.textContent = t.toFixed(dec);
    };
    requestAnimationFrame(step);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  ["temp|v-temp","hum|v-hum","rain|v-rain","wind|v-wind","co2|v-co2"].forEach(s => {
    const [a,b]=s.split("|"); bindSlider(a,b); });
  $("form").addEventListener("submit", runPrediction);
  $("fetchBtn").addEventListener("click", fetchWeather);
  $("trendCity").addEventListener("change", loadTrends);
  $("shareBtn").addEventListener("click", shareLink);
  $("exportBtn").addEventListener("click", exportCSV);
  $("pdfBtn").addEventListener("click", exportPDF);
  $("boardRefresh").addEventListener("click", loadBoard);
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
  animateCounters(); loadMap(); loadTrends(); loadBoard(); loadAccuracy(); loadProof(); renderHistory(); applyUrlParams();
  setInterval(loadBoard, 60000);
});
