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
    $("fetchStatus").textContent = "Live weather unavailable — adjust sliders manually.";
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

  const colors = {low:"#26d07c", medium:"#ffb020", high:"#ff5470"};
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
      <div class="${s.risk === "high" ? "hi" : ""}"><b>${s.rainfall} mm</b>
      ${s.risk.toUpperCase()} risk<br><small>P(high) = ${Math.round(s.high_prob*100)}%</small></div>`).join("");
  }
}

/* Feature 2: interactive India map */
async function loadMap() {
  try {
    const r = await fetch(`${API}/cities`), d = await r.json();
    const g = $("markers");
    g.innerHTML = d.cities.map(c => `
      <g class="city-marker" data-city="${c.name}" style="cursor:pointer">
        <circle class="marker" cx="${c.x}" cy="${c.y}" r="1.8"/>
        <text class="marker-label" x="${c.x+2.5}" y="${c.y+0.8}">${c.name}</text>
      </g>`).join("");
    g.querySelectorAll(".city-marker").forEach(el => el.addEventListener("click", () => selectCity(el.dataset.city)));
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
  animateCounters(); loadMap(); loadTrends();
});
