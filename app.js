/* ClimateShield AI - Frontend logic. Calls the Python API. */

// Local first; replace with your Render URL after deploying the backend.
const API = (window.API_URL !== undefined) ? window.API_URL : "";

const ADVICE = {
  low: "Conditions look stable. Routine monitoring is enough.",
  medium: "Prepare: identify alternate suppliers and buffer inventory.",
  high: "Act now: reroute shipments, increase safety stock, alert partners."
};

function bindSlider(id, out, suffix) {
  const el = document.getElementById(id);
  const label = document.getElementById(out);
  const update = () => label.textContent = el.value;
  el.addEventListener("input", update);
  update();
}

async function loadFeatures() {
  try {
    const r = await fetch(API + "/info");
    if (!r.ok) throw new Error();
    // feature importance is fixed from training (documented in README)
    const data = [
      ["Temperature", 34.54], ["Humidity", 23.62], ["Rainfall", 18.83],
      ["Wind speed", 17.46], ["Season", 4.36], ["Region", 0.87], ["CO₂", 0.32]
    ];
    const box = document.getElementById("features");
    box.innerHTML = data.map(([n, v]) =>
      `<div class="fcard"><div><span>${n}</span><span>${v}%</span></div>
       <div class="track"><div class="fill" style="width:${v}%;background:linear-gradient(90deg,#00d4aa,#6366f1)"></div></div></div>`
    ).join("");
  } catch (e) {
    document.getElementById("features").innerHTML =
      '<p style="color:#93a4bb">Connect the API to display model details.</p>';
  }
}

async function runPrediction(e) {
  e.preventDefault();
  const err = document.getElementById("err");
  err.textContent = "";
  const btn = document.getElementById("run");
  btn.textContent = "Analyzing…";
  btn.disabled = true;

  const payload = {
    temperature: parseFloat(document.getElementById("temp").value),
    humidity: parseFloat(document.getElementById("hum").value),
    rainfall: parseFloat(document.getElementById("rain").value),
    co2_level: parseFloat(document.getElementById("co2").value),
    wind_speed: parseFloat(document.getElementById("wind").value),
    season: document.getElementById("season").value,
    region: document.getElementById("region").value
  };

  try {
    const r = await fetch(API + "/predict", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload)
    });
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || "Request failed");
    }
    const d = await r.json();
    showResult(d);
  } catch (e) {
    err.textContent = "API unreachable: " + e.message + ". Check that the backend is running.";
  } finally {
    btn.textContent = "Analyze →";
    btn.disabled = false;
  }
}

function showResult(d) {
  document.getElementById("idle").hidden = true;
  const out = document.getElementById("out");
  out.hidden = false;

  const risk = document.getElementById("risk");
  risk.textContent = d.risk.toUpperCase() + " RISK";
  risk.className = "risk " + d.risk;
  document.getElementById("conf").textContent = Math.round(d.confidence * 100) + "%";
  document.getElementById("advice").textContent = ADVICE[d.risk] || "";

  const colors = {low:"#10b981", medium:"#f59e0b", high:"#ef4444"};
  const order = ["low", "medium", "high"];
  document.getElementById("bars").innerHTML = order.map(k => `
    <div><span>${k}</span><div class="track"><div class="fill" style="width:0%;background:${colors[k]}"></div></div><span>${Math.round(d.probabilities[k]*100)}%</span></div>
  `).join("");
  requestAnimationFrame(() => {
    document.querySelectorAll("#bars .fill").forEach((el, i) => {
      el.style.width = (d.probabilities[order[i]] * 100) + "%";
    });
  });
}

function animateCounters() {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll("[data-count]").forEach(el => {
    const target = parseFloat(el.dataset.count);
    const dec = parseInt(el.dataset.dec || "0");
    if (reduce) { el.textContent = target.toFixed(dec); return; }
    let start = null;
    const step = ts => {
      if (!start) start = ts;
      const p = Math.min((ts - start) / 1300, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = (target * eased).toFixed(dec);
      if (p < 1) requestAnimationFrame(step);
      else el.textContent = target.toFixed(dec);
    };
    requestAnimationFrame(step);
  });
}

// Cards stay visible by default. CSS handles subtle hover effects.
// (Scroll-hiding caused blank sections in some browsers - removed for reliability.)

document.addEventListener("DOMContentLoaded", () => {
  ["temp|v-temp|°C", "hum|v-hum|%", "rain|v-rain|mm", "wind|v-wind|km/h", "co2|v-co2|ppm"].forEach(s => {
    const [id, out] = s.split("|");
    bindSlider(id, out);
  });
  document.getElementById("form").addEventListener("submit", runPrediction);
  animateCounters();
  loadFeatures();
});
