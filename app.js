/* ClimateShield AI — live weather, air quality, hourly curve, 7-day forecast,
   rule-based future risk and simple precautions.
   All data comes from /api/weather: Google Weather (key kept on the server),
   CPCB AQI calculated from Open-Meteo/CAMS air-quality data, and rule-based
   precautions. The page opens on the visitor's current location (when allowed)
   and refreshes the selected place automatically every 5 minutes while visible. */

const API = (window.API_URL !== undefined) ? window.API_URL : "/api";
const DEFAULT_PLACE = "Basuragadi, Hyderabad, India";
const REFRESH_FALLBACK_MS = 5 * 60 * 1000;   // auto-refresh interval if the server sends none
const LOCATION_WAIT_MS = 8000;               // how long to wait for the browser location prompt
const $ = (id) => document.getElementById(id);
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

let currentRequest = null;   // AbortController for the request in flight
let latestRequestId = 0;
let lastQuery = null;        // { place } or { lat, lon } of the place on screen
let latestData = null;       // last successful payload (kept on screen if a refresh fails)
let refreshTimer = null;     // timeout for the next automatic refresh
let nextRefreshAt = 0;       // timestamp of the next automatic refresh
let refreshing = false;      // true while a background refresh is in flight
let userActionCount = 0;     // bumps whenever the visitor picks a place themselves

/* ------------------------------------------------------------------ */
/* Small helpers                                                       */
/* ------------------------------------------------------------------ */
function esc(value) {
  return String(value == null ? "" : value)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function isNum(v) {
  return v !== null && v !== undefined && v !== "" && Number.isFinite(Number(v));
}

function fmt(v, digits = 0) {
  return isNum(v) ? Number(v).toFixed(digits) : "—";
}

function temp(v) {
  return isNum(v) ? Math.round(Number(v)) + "°" : "—";
}

function tempC(v) {
  return isNum(v) ? Math.round(Number(v)) + "°C" : "—";
}

function riskClass(level) {
  return level === "high" ? "high" : level === "medium" ? "medium" : "low";
}

function riskWord(level) {
  return level === "high" ? "High" : level === "medium" ? "Medium" : "Low";
}

function clockLabel(hms) {
  const m = /^(\d{1,2}):(\d{2})/.exec(String(hms || ""));
  if (!m) return "—";
  let hour = Number(m[1]);
  const suffix = hour >= 12 ? "PM" : "AM";
  hour = hour % 12 || 12;
  return `${hour}:${m[2]} ${suffix}`;
}

function refreshMs() {
  const seconds = latestData && Number(latestData.refresh_seconds);
  return (Number.isFinite(seconds) && seconds > 0) ? seconds * 1000 : REFRESH_FALLBACK_MS;
}

function refreshMinutes() {
  return Math.round(refreshMs() / 60000);
}

function coordsText(lat, lon) {
  if (!isNum(lat) || !isNum(lon)) return "";
  const ns = Number(lat) >= 0 ? "N" : "S";
  const ew = Number(lon) >= 0 ? "E" : "W";
  return `${Math.abs(Number(lat)).toFixed(3)}°${ns}, ${Math.abs(Number(lon)).toFixed(3)}°${ew}`;
}

function uvLabel(v) {
  if (!isNum(v)) return "UV index";
  const n = Number(v);
  if (n <= 2) return "Low";
  if (n <= 5) return "Moderate";
  if (n <= 7) return "High";
  if (n <= 10) return "Very high";
  return "Extreme";
}

function prettifyZone(zone) {
  // Google still returns a few legacy IANA names; show the current city name.
  const legacy = { "Asia/Calcutta": "Asia/Kolkata", "Asia/Saigon": "Asia/Ho_Chi_Minh" };
  const name = legacy[zone] || String(zone || "");
  return name.replace(/_/g, " ");
}

/* Count a number up from 0 to its value. Falls back to the final value when
   animation is off, reduced motion is requested, or performance is unavailable. */
function animateNumber(el, target, duration = 800) {
  if (!el) return;
  const end = Number(target);
  if (!Number.isFinite(end)) { el.textContent = "—"; return; }
  if (typeof performance === "undefined" || typeof window.requestAnimationFrame !== "function" || reduceMotion) {
    el.textContent = String(Math.round(end));
    return;
  }
  const start = performance.now();
  const step = (now) => {
    const t = Math.min(1, Math.max(0, (now - start) / duration));
    const eased = 1 - Math.pow(1 - t, 3);
    el.textContent = String(Math.round(end * eased));
    if (t < 1) window.requestAnimationFrame(step);
  };
  el.textContent = "0";
  window.requestAnimationFrame(step);
}

/* ------------------------------------------------------------------ */
/* Weather icons (inline SVG, two-tone)                                */
/* ------------------------------------------------------------------ */
const CLOUD_PATH = "M18 44h27.5a10 10 0 0 0 1.6-19.8A14.5 14.5 0 0 0 18.6 21 11.5 11.5 0 0 0 18 44Z";

function iconSvg(iconName, conditions = "", extraClass = "") {
  const raw = String(iconName || "").toLowerCase();
  const both = raw + " " + String(conditions || "").toLowerCase();
  let kind = "cloud";
  if (/thunder|storm/.test(both)) kind = "storm";
  else if (/snow|sleet|hail|ice|freez/.test(both)) kind = "snow";
  else if (/shower/.test(both)) kind = /night/.test(raw) ? "showers-night" : "showers-day";
  else if (/rain|drizzle/.test(both)) kind = "rain";
  else if (/fog|haze|mist/.test(both)) kind = "fog";
  else if (/wind/.test(both)) kind = "wind";
  else if (/partly/.test(both)) kind = /night/.test(raw) ? "partly-night" : "partly-day";
  else if (/clear|sun/.test(both)) kind = /night/.test(raw) ? "moon" : "sun";

  const sun = (cx, cy, r) => `<g class="sun"><circle cx="${cx}" cy="${cy}" r="${r}"/>` +
    `<path class="rays" d="M${cx} ${cy - r - 7}v5M${cx} ${cy + r + 2}v5M${cx - r - 7} ${cy}h5M${cx + r + 2} ${cy}h5` +
    `M${cx - r - 5} ${cy - r - 5}l3.5 3.5M${cx + r + 1.5} ${cy + r + 1.5}l3.5 3.5` +
    `M${cx + r + 5} ${cy - r - 5}l-3.5 3.5M${cx - r - 5} ${cy + r + 5}l3.5-3.5"/></g>`;
  const cloud = `<path class="cloud" d="${CLOUD_PATH}"/>`;
  const cloudUp = `<path class="cloud" d="${CLOUD_PATH}" transform="translate(0 -6)"/>`;
  const drops = `<path class="drop" d="M23 46l-2.4 7M33 46l-2.4 7M43 46l-2.4 7"/>`;
  const moon = (x, y, s) => `<path class="moon" transform="translate(${x} ${y}) scale(${s})" d="M22 2a15 15 0 1 0 12 24A16 16 0 0 1 22 2Z"/>`;

  let body = "";
  switch (kind) {
    case "sun":
      body = sun(32, 32, 11);
      break;
    case "moon":
      body = moon(14, 10, 1.15);
      break;
    case "partly-day":
      body = sun(21, 21, 8) + `<path class="cloud" d="${CLOUD_PATH}" transform="translate(6 8) scale(.86)"/>`;
      break;
    case "partly-night":
      body = moon(2, 2, .82) + `<path class="cloud" d="${CLOUD_PATH}" transform="translate(6 8) scale(.86)"/>`;
      break;
    case "rain":
      body = cloudUp + drops;
      break;
    case "showers-day":
      body = sun(18, 16, 6.5) + cloudUp + drops;
      break;
    case "showers-night":
      body = moon(0, 0, .72) + cloudUp + drops;
      break;
    case "storm":
      body = cloudUp + `<path class="bolt" d="M34 36l-7 12h6l-3 10 11-14h-6l4-8Z"/>`;
      break;
    case "snow":
      body = cloudUp + `<g class="snow"><circle cx="22" cy="51" r="2.1"/><circle cx="32" cy="54" r="2.1"/><circle cx="42" cy="51" r="2.1"/></g>`;
      break;
    case "fog":
      body = cloudUp + `<path class="fogline" d="M13 46h38M18 52h28M23 58h18"/>`;
      break;
    case "wind":
      body = `<path class="windline" d="M8 24h28a7 7 0 1 0-7-7M8 34h40a7 7 0 1 1-7 7M8 44h22a6 6 0 1 1-6 6"/>`;
      break;
    default:
      body = cloud;
  }
  return `<svg class="wi ${extraClass}" viewBox="0 0 64 64" aria-hidden="true" focusable="false">${body}</svg>`;
}

const DROPLET_SVG = '<svg class="drop-icon" viewBox="0 0 24 24" width="12" height="12" aria-hidden="true"><path d="M12 3c3.2 4 5.5 6.8 5.5 10a5.5 5.5 0 0 1-11 0C6.5 9.8 8.8 7 12 3Z" fill="currentColor"/></svg>';

/* ------------------------------------------------------------------ */
/* Rendering                                                           */
/* ------------------------------------------------------------------ */
function render(d, animate = true) {
  renderAlert(d);
  renderCurrent(d);
  renderAir(d, animate);
  renderHourly(d, animate);
  renderDaily(d, animate);
  renderRisk(d, animate);
  markChip(lastQuery);
  updateRefreshLabel();
}

function renderAlert(d) {
  const overall = (d.risk && d.risk.overall) || { level: "low" };
  const level = riskClass(overall.level);
  const r24 = d.risk && d.risk.next_24h;
  const r7 = d.risk && d.risk.next_7d;
  const box = $("alertBox");

  if (level === "low") {
    box.className = "alert low";
    box.innerHTML = `<span class="alert-icon" aria-hidden="true">✓</span><div><b>Low risk ahead</b>` +
      `<p>No risk rule is triggered in the next 24 hours or the 7-day forecast. Routine monitoring is enough.</p></div>`;
    return;
  }

  const parts = [];
  if (r24 && r24.level === level && r24.points > 0) parts.push(r24.summary);
  if (r7 && r7.level === level && r7.points > 0 && !parts.includes(r7.summary)) parts.push(r7.summary);
  if (!parts.length) parts.push(level === "high" ? "High-risk conditions are in the forecast." : "Some risk rules are triggered in the forecast.");
  const title = level === "high" ? "High risk ahead" : "Medium risk ahead";
  box.className = `alert ${level}`;
  box.innerHTML = `<span class="alert-icon" aria-hidden="true">${level === "high" ? "!" : "▲"}</span>` +
    `<div><b>${title}</b><p>${esc(parts.join(" "))} See the reasons and recommended action below.</p></div>`;
}

function renderCurrent(d) {
  const c = d.current;
  const p = d.place;
  const level = riskClass(c.risk && c.risk.level);

  $("placeName").textContent = p.name || p.query || "Selected place";
  $("placeSub").textContent = `${coordsText(p.lat, p.lon)}${p.timezone ? " · " + prettifyZone(p.timezone) : ""}`;

  const badge = $("currentBadge");
  badge.className = `badge-risk ${level}`;
  badge.textContent = `${riskWord(level)} now`;

  $("currentCard").dataset.level = level;
  $("currentIcon").innerHTML = iconSvg(c.icon, c.conditions, "wi-xl");
  $("currentTemp").textContent = temp(c.temperature);
  $("currentCond").textContent = c.conditions || "—";
  const feels = isNum(c.feels_like) ? `Feels like ${tempC(c.feels_like)}` : "";
  const rainChance = isNum(c.precip_prob) && c.precip_prob > 0 ? `${Math.round(c.precip_prob)}% chance of rain` : "";
  $("currentFeels").textContent = [feels, rainChance].filter(Boolean).join(" · ") || "Live conditions";
  $("currentRange").textContent = `H ${temp(c.high)}  ·  L ${temp(c.low)}`;
  // Exact place-local time of this refresh (not the older reading time).
  $("currentLocal").textContent = c.updated_label ? `Updated ${c.updated_label} local time` : "";

  const dirText = c.wind_dir_text
    ? `${c.wind_dir_text}${isNum(c.wind_dir) ? " · " + Math.round(c.wind_dir) + "°" : ""}`
    : "Wind direction unavailable";

  const tiles = [
    { label: "Humidity", value: `${fmt(c.humidity, 0)}%`, sub: isNum(c.dew_point) ? `Dew point ${temp(c.dew_point)}` : "Relative humidity" },
    { label: "Rain chance", value: `${fmt(c.precip_prob, 0)}%`, sub: `Rain now ${fmt(c.precip, 1)} mm` },
    { label: "Wind", value: `${fmt(c.wind_speed, 1)} km/h`, sub: dirText },
    { label: "Wind gusts", value: isNum(c.wind_gust) ? `${fmt(c.wind_gust, 1)} km/h` : "—", sub: "Strongest gust" },
    { label: "Cloud cover", value: `${fmt(c.cloud_cover, 0)}%`, sub: "Share of sky covered" },
    { label: "Pressure", value: isNum(c.pressure) ? `${fmt(c.pressure, 0)} hPa` : "—", sub: "Surface pressure" },
    { label: "UV index", value: fmt(c.uv_index, 0), sub: uvLabel(c.uv_index) },
    { label: "Visibility", value: isNum(c.visibility) ? `${fmt(c.visibility, 1)} km` : "—", sub: "How far you can see" },
    { label: "Sunrise", value: clockLabel(c.sunrise), sub: "Local time" },
    { label: "Sunset", value: clockLabel(c.sunset), sub: "Local time" },
  ];
  $("detailsGrid").innerHTML = tiles.map(t =>
    `<div class="detail-tile"><span>${esc(t.label)}</span><b>${esc(t.value)}</b><small>${esc(t.sub)}</small></div>`
  ).join("");

  const src = d.source || {};
  const url = src.url || "https://developers.google.com/maps/documentation/weather";
  const mapsUrl = src.maps_url || "https://maps.google.com";
  const parts = [
    `<a href="${esc(url)}" target="_blank" rel="noopener">Source: Includes weather data from Google</a>`,
    `<a class="google-attrib" href="${esc(mapsUrl)}" target="_blank" rel="noopener" translate="no">Google Maps</a>`,
  ];
  if (c.observed_label) parts.push(`Reading ${esc(c.observed_label)}`);
  parts.push(`Auto-updates every ${refreshMinutes()} minutes`);
  $("sourceLine").innerHTML = parts.join(" · ");
}

/* ------------------------------------------------------------------ */
/* Air quality + precautions                                           */
/* ------------------------------------------------------------------ */
const AQI_LEGEND = [
  ["good", "Good"], ["satisfactory", "Satisfactory"], ["moderate", "Moderate"],
  ["poor", "Poor"], ["very-poor", "Very poor"], ["severe", "Severe"],
];

const PREC_ICONS = {
  health: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z"/><path d="M9 12h2l1-2 1.5 3 1-1H16"/></svg>',
  transport: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="13" rx="2.5"/><path d="M4 11h16M8 17v2.5M16 17v2.5M8.5 14h.01M15.5 14h.01"/></svg>',
  logistics: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5v-9Z"/><path d="M3 7.5 12 12l9-4.5M12 12v9M7.5 5.2l9 4.6"/></svg>',
};

function renderAir(d, animate = true) {
  const card = $("airCard");
  const sourceEl = $("airSource");
  const air = (d.air && isNum(d.air.aqi)) ? d.air : null;
  const src = (air && air.source) || {};
  const omUrl = src.url || "https://open-meteo.com/en/docs/air-quality-api";
  const camsUrl = src.cams_url || "https://atmosphere.copernicus.eu/";

  if (!air) {
    card.dataset.category = "";
    card.classList.add("unavailable");
    card.innerHTML =
      '<div class="air-empty">' +
        '<p class="eyebrow">CPCB air quality index</p>' +
        '<h3>Air quality is temporarily unavailable</h3>' +
        '<p class="muted">We couldn\'t load the air-quality model just now. Weather and risk information on this page is still up to date. The precautions shown use weather data only.</p>' +
      '</div>';
    sourceEl.innerHTML =
      'Air quality data is temporarily unavailable right now. ' +
      '<a href="https://developers.google.com/maps/documentation/weather" target="_blank" rel="noopener">Weather source: Google Weather</a>';
    renderPrecautions(d);
    return;
  }

  const aqi = Math.round(Number(air.aqi));
  const scaleMax = Number(air.scale_max) > 0 ? Number(air.scale_max) : 500;
  const pct = Math.max(0, Math.min(100, (aqi / scaleMax) * 100));
  const catKey = /^(good|satisfactory|moderate|poor|very-poor|severe)$/.test(String(air.category_key || ""))
    ? air.category_key : "moderate";
  const catName = air.category || "—";
  card.dataset.category = catKey;
  card.classList.remove("unavailable");

  const segments = [["good", 10], ["satisfactory", 10], ["moderate", 20], ["poor", 20], ["very-poor", 20], ["severe", 20]]
    .map(([key, width]) => `<i class="aqi-seg ${key}" style="width:${width}%"></i>`).join("");
  const legend = AQI_LEGEND.map(([key, name]) => `<span><i class="aqi-dot ${key}"></i>${name}</span>`).join("");

  const pollutants = Array.isArray(air.pollutants) ? air.pollutants : [];
  const pollutantHtml = pollutants.map(p => {
    const shown = p.value_text != null ? p.value_text : fmt(p.value, 1);
    const avg = Number(p.avg_hours) === 8 ? "8-h avg" : "24-h avg";
    const sub = isNum(p.sub_index) ? ` · sub-index ${Math.round(Number(p.sub_index))}` : "";
    return `<div class="pollutant${p.dominant ? " dominant" : ""}">` +
      `<span class="pollutant-name">${esc(p.label)}</span>` +
      `<b>${esc(shown)}<small>${esc(p.unit || "")}</small></b>` +
      `<small class="pollutant-meta">${avg}${sub}</small>` +
      `</div>`;
  }).join("");

  const ticks = [0, 100, 200, 300, 400, scaleMax]
    .map(v => `<span style="left:${Math.max(0, Math.min(100, (v / scaleMax) * 100)).toFixed(1)}%">${v}</span>`).join("");
  const markerStart = animate ? "0%" : `${pct.toFixed(1)}%`;
  const observed = air.observed_label ? `Model data to ${air.observed_label} local time. ` : "";
  const meta = observed + (air.note || "Calculated from CAMS modelled pollution, not a CPCB station reading.");

  card.innerHTML =
    '<div class="air-head">' +
      '<p class="eyebrow">CPCB air quality index</p>' +
      '<div class="aqi-main">' +
        `<b class="aqi-num" id="aqiNum" data-target="${aqi}">${aqi}</b>` +
        '<div class="aqi-side">' +
          `<span class="aqi-badge ${catKey}">${esc(catName)}</span>` +
          `<small>Main pollutant: <b>${esc(air.dominant || "—")}</b></small>` +
        '</div>' +
      '</div>' +
    '</div>' +
    '<div class="aqi-scale">' +
      `<div class="aqi-track" role="img" aria-label="Air quality index ${aqi} out of ${scaleMax}, ${esc(catName)}">${segments}` +
        `<span class="aqi-marker" style="left:${markerStart}" data-pos="${pct.toFixed(1)}"></span></div>` +
      `<div class="aqi-ticks" aria-hidden="true">${ticks}</div>` +
      `<div class="aqi-legend" aria-hidden="true">${legend}</div>` +
    '</div>' +
    (air.health_effect ? `<p class="aqi-effect">${esc(air.health_effect)}</p>` : "") +
    `<div class="pollutants">${pollutantHtml}</div>` +
    `<p class="air-meta">${esc(meta)}</p>`;

  sourceEl.innerHTML =
    `Air quality data: <a href="${esc(camsUrl)}" target="_blank" rel="noopener">CAMS (Copernicus)</a> via ` +
    `<a href="${esc(omUrl)}" target="_blank" rel="noopener">Open-Meteo</a> · ` +
    'Method: CPCB AQI (24-h and 8-h averages) · Model value, not a CPCB station reading';

  if (animate) {
    animateNumber($("aqiNum"), aqi);
    if (typeof window.requestAnimationFrame === "function") {
      window.requestAnimationFrame(() => {
        const marker = document.querySelector("#airCard .aqi-marker");
        if (marker) marker.style.left = pct.toFixed(1) + "%";
      });
    }
  }

  renderPrecautions(d);
}

function renderPrecautions(d) {
  const grid = $("precGrid");
  const p = d.precautions;
  const groups = p && typeof p === "object" ? [p.health, p.transport, p.logistics].filter(g => g && typeof g === "object") : [];
  if (!groups.length) {
    grid.innerHTML = '<p class="muted prec-empty">Precautions are temporarily unavailable right now.</p>';
    return;
  }
  const note = p.air_available === false
    ? '<p class="prec-note">Air quality could not be loaded just now, so these precautions use weather data only.</p>'
    : "";
  grid.innerHTML = note + groups.map(g => {
    const level = g.level === "high" ? "high" : g.level === "medium" ? "medium" : "low";
    const key = ["health", "transport", "logistics"].includes(g.key) ? g.key : "";
    const items = (Array.isArray(g.items) ? g.items : []).map(x => `<li>${esc(x)}</li>`).join("");
    return `<article class="panel prec-card ${level}">` +
      '<div class="prec-head">' +
        `<span class="prec-icon" aria-hidden="true">${PREC_ICONS[key] || ""}</span>` +
        `<div class="prec-title"><b>${esc(g.title || "")}</b><small>${esc(g.subtitle || "")}</small></div>` +
        `<span class="prec-badge ${level}">${esc(g.label || riskWord(level))}</span>` +
      '</div>' +
      `<ul class="prec-list">${items}</ul>` +
      '</article>';
  }).join("");
}

function renderHourly(d, animate = true) {
  const hours = Array.isArray(d.hourly) ? d.hourly : [];
  const panel = $("hourlyPanel");
  const notice = $("hourlyNotice");
  const chartScroll = $("chartScroll");
  const strip = $("hourStrip");
  const sub = $("hourlySub");

  if (!hours.length) {
    panel.classList.add("unavailable");
    chartScroll.hidden = true;
    strip.hidden = true;
    notice.hidden = false;
    notice.textContent = d.notice || "Hourly forecast is temporarily unavailable for this place.";
    if (sub) sub.textContent = "Hour-by-hour outlook is not available right now.";
    return;
  }

  panel.classList.remove("unavailable");
  chartScroll.hidden = false;
  strip.hidden = false;
  notice.hidden = true;
  if (sub) sub.textContent = `${hours[0].full_label || "Now"} to ${hours[hours.length - 1].full_label || ""} · local time at ${d.place.name}`.replace(/^ · /, "");

  renderChart(hours, animate);

  strip.innerHTML = hours.map((h, i) => {
    const level = riskClass(h.risk);
    return `<div class="hour-card ${level}${i === 0 ? " now" : ""}" title="${esc(h.full_label)} · ${esc(h.conditions || "")}">` +
      `<span class="hour-time">${i === 0 ? "Now" : esc(h.hour_label)}</span>` +
      `<span class="hour-icon">${iconSvg(h.icon, h.conditions)}</span>` +
      `<b class="hour-temp">${temp(h.temperature)}</b>` +
      `<span class="hour-rain">${DROPLET_SVG}${fmt(h.precip_prob, 0)}%</span>` +
      `<span class="hour-risk"><i class="risk-dot ${level}"></i>${riskWord(level)}</span>` +
      `</div>`;
  }).join("");
}

/* ------------------------------------------------------------------ */
/* Hourly SVG chart                                                    */
/* ------------------------------------------------------------------ */
function smoothPath(points, top, bottom) {
  if (!points.length) return "";
  const clamp = (v) => Math.max(top, Math.min(bottom, v));
  let d = `M${points[0].x.toFixed(1)},${points[0].y.toFixed(1)}`;
  for (let i = 0; i < points.length - 1; i++) {
    const p0 = points[i - 1] || points[i];
    const p1 = points[i];
    const p2 = points[i + 1];
    const p3 = points[i + 2] || p2;
    const c1x = p1.x + (p2.x - p0.x) / 6;
    const c1y = clamp(p1.y + (p2.y - p0.y) / 6);
    const c2x = p2.x - (p3.x - p1.x) / 6;
    const c2y = clamp(p2.y - (p3.y - p1.y) / 6);
    d += ` C${c1x.toFixed(1)},${c1y.toFixed(1)} ${c2x.toFixed(1)},${c2y.toFixed(1)} ${p2.x.toFixed(1)},${p2.y.toFixed(1)}`;
  }
  return d;
}

function renderChart(hours, animate = true) {
  const svg = $("hourlyChart");
  const tip = $("chartTip");
  const n = hours.length;
  const W = 760, H = 260, L = 46, R = 18, T = 30, B = 46;
  const plotW = W - L - R, plotH = H - T - B, baseY = T + plotH;

  tip.hidden = true;

  const temps = hours.map(h => (isNum(h.temperature) ? Number(h.temperature) : 0));
  let minT = Math.min(...temps), maxT = Math.max(...temps);
  if (maxT - minT < 1) { maxT += 0.5; minT -= 0.5; }
  else { const pad = Math.max(1, (maxT - minT) * 0.18); maxT += pad; minT -= pad; }

  const step = n > 1 ? plotW / (n - 1) : 0;
  const X = (i) => (n > 1 ? L + i * step : L + plotW / 2);
  const Y = (v) => T + ((maxT - v) / (maxT - minT)) * plotH;

  const points = hours.map((h, i) => ({ x: X(i), y: Y(temps[i]) }));
  const linePath = smoothPath(points, T, baseY);
  const areaPath = n > 1
    ? `${linePath} L${X(n - 1).toFixed(1)},${baseY} L${X(0).toFixed(1)},${baseY} Z`
    : "";

  // Horizontal grid + y-axis temperature labels
  let grid = "";
  for (let k = 0; k <= 3; k++) {
    const value = maxT - ((maxT - minT) * k) / 3;
    const y = Y(value);
    grid += `<line class="chart-grid" x1="${L}" y1="${y.toFixed(1)}" x2="${W - R}" y2="${y.toFixed(1)}"/>` +
      `<text class="axis-label" x="${L - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end">${Math.round(value)}°</text>`;
  }

  // Rain chance bars (drawn behind the temperature line)
  const barW = Math.max(5, Math.min(16, step * 0.42));
  const bars = hours.map((h, i) => {
    const p = Math.max(0, Math.min(100, isNum(h.precip_prob) ? Number(h.precip_prob) : 0));
    const bh = (p / 100) * plotH * 0.55;
    if (bh < 1.5) return "";
    return `<rect class="rain-bar" x="${(X(i) - barW / 2).toFixed(1)}" y="${(baseY - bh).toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" rx="3"/>`;
  }).join("");

  const dots = hours.map((h, i) => {
    const level = riskClass(h.risk);
    const r = i === 0 ? 4.8 : 3.5;
    return `<circle class="temp-dot ${level}${i === 0 ? " now" : ""}" cx="${X(i).toFixed(1)}" cy="${Y(temps[i]).toFixed(1)}" r="${r}"/>`;
  }).join("");

  // X-axis time labels: about 8 across the chart
  const labelEvery = Math.max(1, Math.ceil(n / 8));
  const labelIdx = new Set([0]);
  for (let i = labelEvery; i < n; i += labelEvery) labelIdx.add(i);
  if (n > 1) labelIdx.add(n - 1);
  const sortedLabels = [...labelIdx].sort((a, b) => a - b).filter((i, pos, arr) => !(i === n - 1 && arr[pos - 1] != null && i - arr[pos - 1] < labelEvery / 2 && i !== 0));
  const xLabels = sortedLabels.map(i => {
    const anchor = i === 0 ? "start" : (i === n - 1 ? "end" : "middle");
    return `<text class="axis-label x-label" x="${X(i).toFixed(1)}" y="${H - 14}" text-anchor="${anchor}">${i === 0 ? "Now" : esc(hours[i].hour_label)}</text>`;
  }).join("");

  const minTemp = Math.min(...temps), maxTemp = Math.max(...temps);
  const maxRain = Math.max(0, ...hours.map(h => (isNum(h.precip_prob) ? Number(h.precip_prob) : 0)));
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("aria-label",
    `Hourly forecast for the next ${n} hours. Temperature between ${Math.round(minTemp)} and ${Math.round(maxTemp)} degrees Celsius, peak rain chance ${Math.round(maxRain)} percent.`);
  svg.innerHTML =
    `<defs>` +
      `<linearGradient id="csTempFill" x1="0" y1="0" x2="0" y2="1">` +
        `<stop offset="0%" stop-color="#f5b942" stop-opacity=".28"/><stop offset="100%" stop-color="#f5b942" stop-opacity="0"/>` +
      `</linearGradient>` +
      `<linearGradient id="csRainFill" x1="0" y1="0" x2="0" y2="1">` +
        `<stop offset="0%" stop-color="#6fc3ff" stop-opacity=".55"/><stop offset="100%" stop-color="#6fc3ff" stop-opacity=".14"/>` +
      `</linearGradient>` +
    `</defs>` +
    grid + bars +
    (areaPath ? `<path class="temp-area" d="${areaPath}" fill="url(#csTempFill)"/>` : "") +
    (areaPath ? `<path class="temp-line" d="${linePath}"/>` : "") +
    dots + xLabels +
    `<line class="chart-cursor" id="chartCursor" x1="0" y1="${T}" x2="0" y2="${baseY}" style="display:none"/>` +
    `<circle class="chart-active-dot" id="chartActiveDot" cx="0" cy="0" r="5.2" style="display:none"/>`;

  // Draw the temperature line from left to right (skipped for reduced motion).
  const line = svg.querySelector(".temp-line");
  if (animate && line && !reduceMotion && typeof line.getTotalLength === "function") {
    const len = line.getTotalLength();
    line.style.strokeDasharray = String(len);
    line.style.strokeDashoffset = String(len);
    void line.getBoundingClientRect();
    line.style.transition = "stroke-dashoffset 1.1s cubic-bezier(.4,0,.2,1)";
    line.style.strokeDashoffset = "0";
  }

  // Interactive tooltip (pointer + touch)
  const box = $("chartBox");
  const cursor = svg.querySelector("#chartCursor");
  const activeDot = svg.querySelector("#chartActiveDot");
  let hoverIdx = -1;

  const hideTip = () => {
    hoverIdx = -1;
    tip.hidden = true;
    if (cursor) cursor.style.display = "none";
    if (activeDot) activeDot.style.display = "none";
  };
  const positionTip = () => {
    if (hoverIdx < 0) return;
    const boxRect = box.getBoundingClientRect();
    const svgRect = svg.getBoundingClientRect();
    const cxPx = (X(hoverIdx) / W) * svgRect.width + (svgRect.left - boxRect.left);
    const tipW = tip.offsetWidth || 190;
    const half = tipW / 2 + 8;
    const maxX = Math.max(half, boxRect.width - half);
    tip.style.left = Math.max(half, Math.min(maxX, cxPx)) + "px";
    tip.style.top = "6px";
  };
  const moveTip = (evt) => {
    const rect = svg.getBoundingClientRect();
    if (!rect.width) return;
    const vbX = ((evt.clientX - rect.left) / rect.width) * W;
    let idx = n > 1 ? Math.round((vbX - L) / step) : 0;
    idx = Math.max(0, Math.min(n - 1, idx));
    if (idx !== hoverIdx) {
      hoverIdx = idx;
      const h = hours[idx];
      const cx = X(idx), cy = Y(temps[idx]);
      if (cursor) { cursor.setAttribute("x1", cx.toFixed(1)); cursor.setAttribute("x2", cx.toFixed(1)); cursor.style.display = "block"; }
      if (activeDot) { activeDot.setAttribute("cx", cx.toFixed(1)); activeDot.setAttribute("cy", cy.toFixed(1)); activeDot.style.display = "block"; }
      tip.innerHTML = `<b>${esc(h.full_label)}</b>` +
        `<span>${tempC(h.temperature)} · ${esc(h.conditions || "—")}</span>` +
        `<span>Rain ${fmt(h.precip_prob, 0)}% · ${fmt(h.precip, 1)} mm</span>` +
        `<span>Wind ${fmt(h.wind_speed, 1)} km/h${isNum(h.wind_gust) ? " · gust " + fmt(h.wind_gust, 1) : ""}</span>` +
        `<span class="tip-risk ${riskClass(h.risk)}">${riskWord(h.risk)} risk</span>`;
      tip.hidden = false;
    }
    positionTip();
  };

  svg.onpointermove = moveTip;
  svg.onpointerdown = moveTip;
  svg.onpointerleave = hideTip;
  svg.onpointercancel = hideTip;
  $("chartScroll").onscroll = hideTip;
}

/* ------------------------------------------------------------------ */
/* 7-day forecast                                                      */
/* ------------------------------------------------------------------ */
function renderDaily(d, animate = true) {
  const days = Array.isArray(d.daily) ? d.daily.slice(0, 7) : [];
  const grid = $("dayGrid");
  if (!days.length) { grid.innerHTML = '<p class="muted">7-day forecast is unavailable right now.</p>'; return; }
  // Silent 5-minute refreshes rebuild cards without replaying the scroll reveal.
  const revealCls = animate ? "reveal" : "reveal visible settled";

  const lows = days.map(x => (isNum(x.temp_min) ? Number(x.temp_min) : Infinity));
  const highs = days.map(x => (isNum(x.temp_max) ? Number(x.temp_max) : -Infinity));
  const weekMin = Math.min(...lows), weekMax = Math.max(...highs);
  const span = Math.max(1, weekMax - weekMin);

  grid.innerHTML = days.map((day, i) => {
    const level = riskClass(day.risk && day.risk.level);
    const lo = isNum(day.temp_min) ? Number(day.temp_min) : weekMin;
    const hi = isNum(day.temp_max) ? Number(day.temp_max) : weekMax;
    const left = Math.max(0, Math.min(100, ((lo - weekMin) / span) * 100));
    const width = Math.max(6, Math.min(100 - left, ((hi - lo) / span) * 100));
    return `<article class="panel day-card ${level} ${revealCls}" style="--d:${(i * 0.05).toFixed(2)}s">` +
      `<div class="day-top"><b>${esc(day.weekday)}</b><span>${esc(day.date_label)}</span></div>` +
      `<div class="day-icon">${iconSvg(day.icon, day.conditions)}</div>` +
      `<p class="day-cond">${esc(day.conditions || "—")}</p>` +
      `<div class="day-temps"><b>${temp(day.temp_max)}</b><span>${temp(day.temp_min)}</span></div>` +
      `<div class="range-track" aria-hidden="true"><i class="range-fill" style="left:${left.toFixed(1)}%;width:${width.toFixed(1)}%"></i></div>` +
      `<div class="day-foot">` +
        `<span class="rain-chance">${DROPLET_SVG}${fmt(day.precip_prob, 0)}%</span>` +
        `<span class="badge-risk ${level}">${riskWord(level)}</span>` +
      `</div>` +
      `<p class="day-wind">${fmt(day.wind_speed, 0)} km/h wind</p>` +
      `</article>`;
  }).join("");
}

/* ------------------------------------------------------------------ */
/* Future risk                                                         */
/* ------------------------------------------------------------------ */
function summaryCard(opts, animate = true) {
  const { kicker, title, subtitle, risk, delay = "0s" } = opts;
  const revealCls = animate ? "reveal" : "reveal visible settled";
  if (!risk) {
    return `<article class="panel risk-card unavailable ${revealCls}" style="--d:${delay}">` +
      `<div class="risk-head"><div><p class="eyebrow">${esc(kicker)}</p><h3>${esc(title)}</h3><p class="muted">${esc(subtitle)}</p></div></div>` +
      `<p class="risk-summary">${esc(opts.empty || "This check is not available right now.")}</p></article>`;
  }
  const level = riskClass(risk.level);
  const reasons = (risk.reasons || []).map(r => `<li>${esc(r)}</li>`).join("");
  return `<article class="panel risk-card ${level} ${revealCls}" style="--d:${delay}">` +
    `<div class="risk-head">` +
      `<div><p class="eyebrow">${esc(kicker)}</p><h3>${esc(title)}</h3><p class="muted">${esc(subtitle)}</p></div>` +
      `<span class="badge-risk ${level}">${riskWord(level)}</span>` +
    `</div>` +
    `<div class="score-row">` +
      `<div class="score-track" role="img" aria-label="Risk score ${Math.round(risk.score)} out of 100"><div class="score-fill ${level}" data-width="${Math.round(risk.score)}"></div></div>` +
      `<b class="score-num">${Math.round(risk.score)}<small>/100</small></b>` +
    `</div>` +
    `<p class="risk-summary">${esc(risk.summary || "")}</p>` +
    `<div class="risk-block"><span class="risk-label">Why</span><ul class="risk-reasons">${reasons}</ul></div>` +
    `<div class="risk-action"><span class="risk-label">Recommended action</span><p>${esc(risk.action || "")}</p></div>` +
    `</article>`;
}

function renderRisk(d, animate = true) {
  const risk = d.risk || {};
  const notice = $("riskNotice");
  if (d.notice) { notice.hidden = false; notice.textContent = d.notice; }
  else { notice.hidden = true; notice.textContent = ""; }
  const revealCls = animate ? "reveal" : "reveal visible settled";

  $("riskSummary").innerHTML =
    summaryCard({
      kicker: "Hour-by-hour check",
      title: "Next 24 hours",
      subtitle: "Worst hour between now and this time tomorrow",
      risk: risk.next_24h,
      empty: "Hourly forecast is temporarily unavailable, so the next-24-hour risk cannot be calculated right now. The 7-day risk below still uses the daily forecast.",
      delay: "0s",
    }, animate) +
    summaryCard({
      kicker: "Day-by-day check",
      title: "Next 7 days",
      subtitle: "Worst day in the 7-day forecast",
      risk: risk.next_7d,
      empty: "7-day risk is not available right now.",
      delay: "0.08s",
    }, animate);

  const days = Array.isArray(d.daily) ? d.daily.slice(0, 7) : [];
  $("riskDays").innerHTML = days.map((day, i) => {
    const r = day.risk || {};
    const level = riskClass(r.level);
    const reasons = (r.reasons || []).map(x => `<li>${esc(x)}</li>`).join("");
    return `<article class="panel risk-day ${level} ${revealCls}" style="--d:${(i * 0.04).toFixed(2)}s">` +
      `<div class="risk-day-head"><div><b>${esc(day.weekday)}</b><span>${esc(day.date_label)}</span></div>` +
      `<span class="badge-risk ${level}">${riskWord(level)}</span></div>` +
      `<ul class="risk-reasons">${reasons}</ul>` +
      `<p class="risk-day-action"><span class="risk-label">Do</span> ${esc(r.action || "")}</p>` +
      `</article>`;
  }).join("") || '<p class="muted">Day-by-day risk is unavailable right now.</p>';

  const rules = Array.isArray(risk.rules) ? risk.rules : [];
  $("rulesGrid").innerHTML = rules.map(rule =>
    `<div class="rule"><b>${esc(rule.label)}</b><span>${esc(rule.rule)}</span><small>${esc(rule.detail)}</small></div>`
  ).join("");

  // Animate the score bars from 0 to their value (CSS transition handles reduced motion).
  requestAnimationFrame(() => {
    document.querySelectorAll("#riskSummary .score-fill").forEach(el => {
      el.style.width = Math.max(0, Math.min(100, Number(el.dataset.width) || 0)) + "%";
    });
  });
}

/* ------------------------------------------------------------------ */
/* Reveal-on-scroll                                                    */
/* ------------------------------------------------------------------ */
let revealObserver = null;
function setupReveal() {
  if (reduceMotion || !("IntersectionObserver" in window)) {
    revealObserver = null;
    return;
  }
  revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        el.classList.add("visible");
        revealObserver.unobserve(el);
        // After the staggered reveal finishes, drop the delay so hover effects stay quick.
        window.setTimeout(() => el.classList.add("settled"), 800);
      }
    });
  }, { threshold: 0.08, rootMargin: "0px 0px -24px 0px" });
}

function observeReveals(root) {
  const nodes = (root || document).querySelectorAll(".reveal:not(.visible):not(.observed)");
  if (reduceMotion || !revealObserver) {
    nodes.forEach(el => { el.classList.add("visible", "settled"); });
    return;
  }
  nodes.forEach(el => { el.classList.add("observed"); revealObserver.observe(el); });
}

/* ------------------------------------------------------------------ */
/* Chip highlight + view states                                        */
/* ------------------------------------------------------------------ */
function markChip(query) {
  const place = query && query.place ? query.place : null;
  document.querySelectorAll("#chips .chip").forEach(chip => {
    chip.classList.toggle("active", !!place && chip.dataset.place === place);
  });
}

function setView(state) {
  const loading = state === "loading";
  const error = state === "error";
  const ready = state === "ready";
  $("loading").hidden = !loading;
  $("loading").setAttribute("aria-hidden", loading ? "false" : "true");
  $("error").hidden = !error;
  $("dashboard").hidden = !ready;
}

function setStatus(text) {
  $("status").textContent = text || "";
}

/* ------------------------------------------------------------------ */
/* Loading data                                                        */
/* ------------------------------------------------------------------ */
function requestUrl(query, opts = {}) {
  const params = new URLSearchParams();
  if (query.place) params.set("place", query.place);
  else { params.set("lat", query.lat); params.set("lon", query.lon); }
  // fresh=1 tells the server to skip both caches (manual "Refresh now" click).
  if (opts.fresh) params.set("fresh", "1");
  return `${API}/weather?${params.toString()}`;
}

function updateUrl(query) {
  try {
    const url = new URL(window.location.href);
    url.search = "";
    if (query.place) url.searchParams.set("place", query.place);
    else { url.searchParams.set("lat", query.lat); url.searchParams.set("lon", query.lon); }
    window.history.replaceState(null, "", url.toString());
  } catch (err) { /* URL sync is optional */ }
}

async function load(query, opts = {}) {
  // A silent refresh keeps the dashboard on screen and just swaps in new data.
  const silent = !!opts.silent && !!latestData;
  lastQuery = query;
  const label = opts.label || query.place || "your location";

  clearRefreshTimer();
  if (currentRequest) currentRequest.abort();
  const controller = new AbortController();
  currentRequest = controller;
  const requestId = ++latestRequestId;

  if (silent) {
    refreshing = true;
    updateRefreshLabel();
  } else {
    refreshing = false;
    setView("loading");
    $("loadingPlace").textContent = opts.loadingMessage || `Loading live weather for ${label}…`;
    setStatus(opts.loadingMessage || `Loading live weather for ${label}…`);
    $("errorText").textContent = "";
    markChip(query);
    updateRefreshLabel();
  }

  try {
    const response = await fetch(requestUrl(query, { fresh: !!opts.fresh }), {
      signal: controller.signal,
      cache: "no-store",
      headers: { Accept: "application/json" },
    });
    let data = null;
    try { data = await response.json(); } catch (err) { data = null; }
    if (requestId !== latestRequestId) return;
    if (!response.ok) {
      throw new Error((data && data.error) || `The weather request failed (error ${response.status}). Please try again.`);
    }
    if (!data || !data.current || !data.daily) {
      throw new Error("The weather service sent an incomplete response. Please try again.");
    }

    try {
      render(data, !silent);
    } catch (renderErr) {
      console.error("Weather render failed:", renderErr);
      throw new Error("The weather data came back in an unexpected form. Please try again.");
    }

    const wasRefreshing = silent && !!latestData;
    latestData = data;
    setView("ready");
    if (!silent) observeReveals($("dashboard"));
    updateUrl(query);
    const name = (data.place && data.place.name) || label;
    const updated = data.current.updated_label || data.current.observed_label || "";
    setStatus(
      (opts.manual ? "Refreshed just now. " : "") +
      (opts.note ? opts.note + " " : "") +
      `Showing live weather for ${name} · updated ${updated} local time. Auto-updates every ${refreshMinutes()} minutes.`
    );
    if (wasRefreshing) flashUpdated();
    if (opts.scroll) {
      const target = $("alertBox");
      if (target && target.scrollIntoView) target.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
    }
  } catch (err) {
    if (err && err.name === "AbortError") return;
    if (requestId !== latestRequestId) return;
    const message = (err && err.message) ? err.message : "Something went wrong while loading the weather. Please try again.";
    if (silent) {
      // Keep the last good weather on screen and just explain the failed refresh.
      const shown = latestData && latestData.current && latestData.current.updated_label;
      setStatus(
        `Couldn't refresh the weather just now. Still showing the ${shown ? shown + " " : "last "}update; trying again in ${refreshMinutes()} minutes.`
      );
      updateRefreshLabel();
    } else {
      $("errorText").textContent = message;
      setView("error");
      setStatus("Could not load the weather. " + message);
      observeReveals($("error"));
    }
  } finally {
    if (currentRequest === controller) currentRequest = null;
    if (requestId === latestRequestId) {
      refreshing = false;
      if (lastQuery) scheduleRefresh();
      else updateRefreshLabel();
    }
  }
}

function flashUpdated() {
  const el = $("currentTemp");
  if (!el || reduceMotion) return;
  el.classList.remove("just-updated");
  void el.offsetWidth;   // restart the highlight animation
  el.classList.add("just-updated");
  window.setTimeout(() => el.classList.remove("just-updated"), 1000);
}

/* ------------------------------------------------------------------ */
/* Auto-refresh every 5 minutes                                        */
/* ------------------------------------------------------------------ */
function clearRefreshTimer() {
  if (refreshTimer) {
    window.clearTimeout(refreshTimer);
    refreshTimer = null;
  }
}

function updateRefreshLabel() {
  const line = $("refreshLine");
  const text = $("refreshText");
  const btn = $("refreshBtn");
  const btnText = $("refreshBtnText");
  if (btn) {
    btn.disabled = refreshing || !lastQuery;
    btn.classList.toggle("spinning", refreshing);
    if (btnText) btnText.textContent = refreshing ? "Refreshing…" : "Refresh now";
  }
  if (!line || !text) return;
  line.classList.toggle("updating", refreshing);
  if (refreshing) {
    text.textContent = "Updating now…";
    return;
  }
  const every = `Auto-updates every ${refreshMinutes()} minutes`;
  if (!lastQuery || !nextRefreshAt) {
    text.textContent = every;
    return;
  }
  const remaining = Math.max(0, Math.ceil((nextRefreshAt - Date.now()) / 1000));
  const mm = Math.floor(remaining / 60);
  const ss = String(remaining % 60).padStart(2, "0");
  text.textContent = `${every} · next update in ${mm}:${ss}`;
}

function scheduleRefresh(delay) {
  clearRefreshTimer();
  const wait = (delay === undefined) ? refreshMs() : Math.max(0, delay);
  nextRefreshAt = Date.now() + wait;
  if (!document.hidden) refreshTimer = window.setTimeout(onRefreshDue, wait);
  updateRefreshLabel();
}

function armRefreshTimer() {
  clearRefreshTimer();
  if (document.hidden || !lastQuery || !nextRefreshAt) return;
  refreshTimer = window.setTimeout(onRefreshDue, Math.max(0, nextRefreshAt - Date.now()));
}

function onRefreshDue() {
  refreshTimer = null;
  if (document.hidden || !lastQuery) return;
  if (currentRequest) {          // a request is already running; try again later
    scheduleRefresh();
    return;
  }
  const silent = !$("dashboard").hidden && !!latestData;
  load(lastQuery, { silent });
}

function manualRefresh() {
  // "Refresh now": ask the server for a brand-new Google Weather lookup
  // (fresh=1 skips both caches), update the shown place in place and reset the timer.
  if (!lastQuery || currentRequest) return;
  const silent = !$("dashboard").hidden && !!latestData;
  load(lastQuery, { silent, fresh: true, manual: true });
}

/* ------------------------------------------------------------------ */
/* Events                                                              */
/* ------------------------------------------------------------------ */
function submitTypedPlace() {
  const input = $("placeInput");
  const place = input.value.replace(/\s+/g, " ").trim();
  if (!place) {
    setStatus("Type a village, town, city or address first.");
    input.focus();
    return;
  }
  if (place.length > 100) {
    setStatus("That place name is too long. Please keep it under 100 characters.");
    return;
  }
  userActionCount += 1;
  load({ place }, { scroll: true });
}

function loadDefaultPlace(note, loadingMessage) {
  $("placeInput").value = DEFAULT_PLACE;
  load({ place: DEFAULT_PLACE }, { note, loadingMessage });
}

function startWithCurrentLocation() {
  // No ?place= or ?lat=&lon= in the URL: open on the visitor's current location.
  if (!navigator.geolocation) {
    loadDefaultPlace(
      "Your browser does not share location, so here is the default place. Search for your village, town or city.",
      "Loading live weather…"
    );
    return;
  }

  setView("loading");
  markChip(null);
  $("loadingPlace").textContent = "Finding your current location…";
  setStatus("Finding your current location…");
  updateRefreshLabel();

  const attempt = userActionCount;
  let geoAnswered = false;
  let fallbackStarted = false;

  const usePosition = (pos) => {
    const lat = Number(pos.coords.latitude).toFixed(4);
    const lon = Number(pos.coords.longitude).toFixed(4);
    $("placeInput").value = "";
    load({ lat, lon }, { label: "your location", loadingMessage: "Loading live weather for your location…" });
  };

  const giveUp = (note) => {
    if (fallbackStarted || userActionCount !== attempt) return;
    fallbackStarted = true;
    loadDefaultPlace(note, "Loading live weather…");
  };

  const waitTimer = window.setTimeout(() => {
    // The browser's permission prompt is still unanswered: show the default
    // place meanwhile. If the visitor allows location later, we switch to it.
    if (!geoAnswered) {
      giveUp("Location permission was not answered, so here is the default place. Allow location for your own weather.");
    }
  }, LOCATION_WAIT_MS);

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      geoAnswered = true;
      window.clearTimeout(waitTimer);
      if (userActionCount !== attempt) return;   // visitor already chose another place
      fallbackStarted = true;                      // replace any default place being loaded
      usePosition(pos);
    },
    (err) => {
      geoAnswered = true;
      window.clearTimeout(waitTimer);
      const code = err && err.code;
      let note = "Your location is not available, so here is the default place. Search for your village, town or city.";
      if (code === 1) note = "Location permission is blocked, so here is the default place. Allow location in your browser or search for a place.";
      else if (code === 3) note = "Finding your location took too long, so here is the default place. Search for your village, town or city.";
      giveUp(note);
    },
    { enableHighAccuracy: false, timeout: 9000, maximumAge: 60000 }
  );
}

function useMyLocation() {
  if (!navigator.geolocation) {
    setStatus("Your browser does not share location. Search for a village, town or city instead.");
    return;
  }
  userActionCount += 1;
  const btn = $("locBtn");
  btn.disabled = true;
  const original = btn.innerHTML;
  btn.textContent = "Finding you…";
  setStatus("Getting your location…");
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      btn.disabled = false;
      btn.innerHTML = original;
      const lat = Number(pos.coords.latitude).toFixed(4);
      const lon = Number(pos.coords.longitude).toFixed(4);
      $("placeInput").value = "";
      load({ lat, lon }, { label: "your location", scroll: true });
    },
    (err) => {
      btn.disabled = false;
      btn.innerHTML = original;
      const code = err && err.code;
      let message;
      if (code === 1) message = "Location permission was blocked. Search for your village, town or city instead.";
      else if (code === 3) message = "Finding your location took too long. Please try again or search instead.";
      else message = "Your location is not available right now. Search for your village, town or city instead.";
      if (!lastQuery && !latestData) {
        // Nothing on screen yet (e.g. the button was clicked while the first
        // location prompt was still open): never leave the page stuck loading.
        loadDefaultPlace(
          "Location is not available, so here is the default place. Search for your village, town or city.",
          "Loading live weather…"
        );
      } else {
        setStatus(message);
      }
    },
    { enableHighAccuracy: false, timeout: 10000, maximumAge: 60000 }
  );
}

document.addEventListener("DOMContentLoaded", () => {
  setupReveal();

  $("placeForm").addEventListener("submit", (evt) => {
    evt.preventDefault();
    submitTypedPlace();
  });

  $("chips").addEventListener("click", (evt) => {
    const chip = evt.target.closest(".chip");
    if (!chip) return;
    const place = chip.dataset.place;
    if (!place) return;
    userActionCount += 1;
    $("placeInput").value = place;
    load({ place }, { scroll: true });
  });

  $("locBtn").addEventListener("click", useMyLocation);
  $("refreshBtn").addEventListener("click", manualRefresh);

  $("retryBtn").addEventListener("click", () => {
    userActionCount += 1;
    if (lastQuery) load(lastQuery);
  });

  // Pause the countdown/auto-refresh while the tab is hidden; catch up when it returns.
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      clearRefreshTimer();
      return;
    }
    updateRefreshLabel();
    if (!lastQuery) return;
    if (!nextRefreshAt || Date.now() >= nextRefreshAt) {
      if (!currentRequest) onRefreshDue();
    } else {
      armRefreshTimer();
    }
  });

  window.setInterval(updateRefreshLabel, 1000);

  // Start from ?place= or ?lat=&lon=; otherwise use the visitor's current location.
  const params = new URLSearchParams(window.location.search);
  const place = (params.get("place") || "").trim();
  const lat = params.get("lat"), lon = params.get("lon");
  if (place) {
    $("placeInput").value = place;
    load({ place });
  } else if (isNum(lat) && isNum(lon) && Math.abs(Number(lat)) <= 90 && Math.abs(Number(lon)) <= 180) {
    load({ lat: Number(lat).toFixed(4), lon: Number(lon).toFixed(4) }, { label: "your location" });
  } else {
    startWithCurrentLocation();
  }
});
