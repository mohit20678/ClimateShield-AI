"""Live weather, hourly + 7-day forecast and rule-based future risk.

Data source: Visual Crossing Weather API (Timeline endpoint), called with the
server-side VISUAL_CROSSING_API_KEY environment variable. The key never reaches
the browser. Responses are cached in memory for 2 hours and at the edge for the
same period, which keeps usage well inside the free plan's monthly allowance.

Per fresh place we fetch:
  * current conditions + daily forecast  (one request; the page shows 7 days)
  * 48 hourly records (today + tomorrow)  (one request)
"""
import gzip
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, time as dt_time, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from shared import (  # noqa: E402
    ATTRIBUTION, PROVIDER, PROVIDER_URL, RULES, BaseHandler, assess_risk,
    compass_text, num, reply,
)

VC_BASE = "https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/"
KEY_ENV = "VISUAL_CROSSING_API_KEY"
CACHE_TTL = 2 * 60 * 60          # 2 hours
CACHE_HEADER = "public, max-age=0, s-maxage=7200, stale-while-revalidate=300"
CACHE_MAX = 128
MAX_PLACE_LENGTH = 100

CURRENT_ELEMENTS = (
    "datetime,temp,feelslike,humidity,precip,precipprob,windgust,windspeed,winddir,"
    "pressure,visibility,cloudcover,conditions,icon,sunrise,sunset,uvindex,dew"
)
DAY_ELEMENTS = (
    "datetime,tempmax,tempmin,temp,feelslike,feelslikemax,feelslikemin,humidity,"
    "precip,precipprob,windspeed,windgust,winddir,conditions,icon,sunrise,sunset,"
    "uvindex,severerisk"
)
HOUR_ELEMENTS = (
    "datetime,temp,feelslike,humidity,precip,precipprob,snow,windgust,windspeed,"
    "winddir,cloudcover,conditions,icon,uvindex"
)

_cache = {}


class WeatherError(Exception):
    """An error that is safe to show to the user (never contains the API key)."""

    def __init__(self, message, status=502):
        super().__init__(message)
        self.message = message
        self.status = status


# ---------------------------------------------------------------------------
# Request validation
# ---------------------------------------------------------------------------
def _clean_place(raw):
    text = "".join(ch for ch in str(raw or "") if ord(ch) >= 32)
    text = " ".join(text.split())
    if not text:
        raise WeatherError("Type a village, town, city or address to check its weather.", 400)
    if len(text) > MAX_PLACE_LENGTH:
        raise WeatherError("That place name is too long. Please keep it under 100 characters.", 400)
    return text


def parse_query(query_string):
    """Read ?place=... or ?lat=..&lon=.. and return (query, is_coords, cache_key)."""
    params = urllib.parse.parse_qs(query_string or "", keep_blank_values=True)
    lat_raw = (params.get("lat") or [""])[0].strip()
    lon_raw = (params.get("lon") or [""])[0].strip()

    if lat_raw or lon_raw:
        if not (lat_raw and lon_raw):
            raise WeatherError("Location coordinates are incomplete.", 400)
        lat, lon = num(lat_raw), num(lon_raw)
        if lat is None or lon is None or not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
            raise WeatherError("Location coordinates are not valid.", 400)
        query = f"{lat:.4f},{lon:.4f}"
        return query, True, "coords:" + query

    place = (params.get("place") or params.get("q") or [""])[0]
    place = _clean_place(place)
    return place, False, "place:" + " ".join(place.lower().split())


# ---------------------------------------------------------------------------
# Visual Crossing calls
# ---------------------------------------------------------------------------
def _api_url(path, params):
    key = (os.environ.get(KEY_ENV) or "").strip()
    if not key:
        raise WeatherError(
            "Live weather is not set up yet: the server is missing its Visual Crossing API key.",
            503,
        )
    query = dict(params)
    query["key"] = key
    return VC_BASE + path + "?" + urllib.parse.urlencode(query)


def _error_from_http(status, body_text):
    text = (body_text or "").lower()
    if status in (401, 403) or "api key" in text or "apikey" in text or "access key" in text:
        return WeatherError(
            "The weather service key was rejected. Please check the server's Visual Crossing API key setup.",
            503,
        )
    if status == 429:
        return WeatherError(
            "The weather service request limit was reached. Please try again later.",
            429,
        )
    if status == 400:
        if any(word in text for word in ("location", "not found", "invalid", "no such", "unable to")):
            return WeatherError(
                "We couldn't find that place. Check the spelling or add the state and country "
                "(for example: \"Basuragadi, Hyderabad, India\").",
                404,
            )
        return WeatherError("That place name was not accepted. Please try a different spelling.", 400)
    if status == 404:
        return WeatherError("We couldn't find that place. Check the spelling and try again.", 404)
    return WeatherError(
        "The weather service had a problem just now. Please try again in a moment.",
        502,
    )


def _http_json(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "ClimateShieldAI/1.0 (live weather dashboard)",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            raw = response.read()
            encoding = (response.headers.get("Content-Encoding") or "").lower()
    except urllib.error.HTTPError as exc:
        try:
            raw_err = exc.read()
            if raw_err[:2] == b"\x1f\x8b":
                raw_err = gzip.decompress(raw_err)
            body = raw_err.decode("utf-8", "replace")
        except Exception:
            body = ""
        raise _error_from_http(exc.code, body) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise WeatherError(
            "The weather service could not be reached. Please try again in a moment.",
            504,
        ) from None

    if encoding == "gzip" or raw[:2] == b"\x1f\x8b":
        try:
            raw = gzip.decompress(raw)
        except OSError:
            raise WeatherError("The weather service sent an unreadable response.", 502) from None
    try:
        data = json.loads(raw.decode("utf-8", "replace"))
    except ValueError:
        raise WeatherError("The weather service sent an unexpected response. Please try again.", 502) from None
    if not isinstance(data, dict):
        raise WeatherError("The weather service sent an unexpected response. Please try again.", 502)
    return data


# ---------------------------------------------------------------------------
# Formatting helpers (all display times are for the selected place's clock)
# ---------------------------------------------------------------------------
def _round(value, digits=1):
    return None if value is None else round(value, digits)


def _hour_label(moment):
    hour12 = moment.hour % 12 or 12
    suffix = "AM" if moment.hour < 12 else "PM"
    return f"{hour12} {suffix}"


def _clock_label(moment):
    hour12 = moment.hour % 12 or 12
    suffix = "AM" if moment.hour < 12 else "PM"
    return f"{hour12}:{moment.minute:02d} {suffix}"


def _day_label(day, base_day):
    if day == base_day:
        return "Today"
    if day == base_day + timedelta(days=1):
        return "Tomorrow"
    return day.strftime("%a")


def _parse_hour_datetime(day_date, raw):
    text = str(raw or "")
    if "T" in text:
        try:
            return datetime.fromisoformat(text).replace(tzinfo=None)
        except ValueError:
            return None
    try:
        return datetime.combine(day_date, dt_time.fromisoformat(text))
    except ValueError:
        return None


def _parse_day_date(raw):
    try:
        return date.fromisoformat(str(raw)[:10])
    except (TypeError, ValueError):
        return None


def _wind_for_risk(speed, gust):
    values = [v for v in (speed, gust) if v is not None]
    return max(values) if values else 0.0


def _compact_risk(risk):
    """Risk fields used by 24h / 7d summary cards (no driver list needed there)."""
    return {
        "level": risk["level"],
        "score": risk["score"],
        "points": risk["points"],
        "max_points": risk["max_points"],
        "reasons": list(risk["reasons"]),
        "action": risk["action"],
        "primary_driver": risk["primary_driver"],
    }


# ---------------------------------------------------------------------------
# Building the forecast payload
# ---------------------------------------------------------------------------
def build_forecast(query, is_coords=False):
    first_path = urllib.parse.quote(query, safe="")
    url1 = _api_url(first_path, {
        "unitGroup": "metric",
        "include": "current,days",
        "elements": CURRENT_ELEMENTS + "," + DAY_ELEMENTS,
        "contentType": "json",
        "lang": "en",
    })
    data = _http_json(url1)

    days_raw = [d for d in (data.get("days") or []) if isinstance(d, dict)]
    current_raw = data.get("currentConditions")
    if not days_raw or not isinstance(current_raw, dict):
        raise WeatherError("The weather service did not return a forecast for that place. Please try again.", 502)

    lat, lon = num(data.get("latitude")), num(data.get("longitude"))
    if lat is None or lon is None:
        raise WeatherError("The weather service did not return a usable forecast for that place.", 502)

    now_utc = datetime.now(timezone.utc)
    offset_seconds = int(round(num(data.get("tzoffset"), 0.0) * 3600))
    local_tz = timezone(timedelta(seconds=offset_seconds))
    local_now = now_utc.astimezone(local_tz)

    base_day = _parse_day_date(days_raw[0].get("datetime")) or local_now.date()
    notice = ""

    # --- Hourly records: today + tomorrow at the resolved coordinates ---------
    hourly = []
    hourly_risks = []
    hours_raw = []
    try:
        start_day, end_day = base_day, base_day + timedelta(days=1)
        coords_path = f"{lat:.4f},{lon:.4f}/{start_day.isoformat()}/{end_day.isoformat()}"
        url2 = _api_url(coords_path, {
            "unitGroup": "metric",
            "include": "hours",
            "elements": HOUR_ELEMENTS,
            "contentType": "json",
            "lang": "en",
        })
        hours_data = _http_json(url2)
        for day_block in hours_data.get("days") or []:
            block_date = _parse_day_date(day_block.get("datetime"))
            for h in day_block.get("hours") or []:
                if not isinstance(h, dict):
                    continue
                hour_dt = _parse_hour_datetime(block_date or base_day, h.get("datetime"))
                if hour_dt is not None:
                    hours_raw.append((hour_dt, h))
    except WeatherError:
        hours_raw = []
        notice = "Hourly forecast is temporarily unavailable, so the next-24-hour risk is not shown."

    # Current local time from the weather record itself (fall back to server clock).
    current_time_text = str(current_raw.get("datetime") or "")
    try:
        current_time = dt_time.fromisoformat(current_time_text)
        now_at_place = datetime.combine(base_day, current_time.replace(tzinfo=None))
    except ValueError:
        now_at_place = local_now.replace(tzinfo=None, second=0, microsecond=0)

    hours_raw.sort(key=lambda pair: pair[0])
    start_hour = now_at_place.replace(minute=0, second=0, microsecond=0)
    for hour_dt, h in hours_raw:
        if hour_dt < start_hour:
            continue
        if len(hourly_risks) >= 24:
            break
        temp = num(h.get("temp"))
        precip = num(h.get("precip"), 0.0) or 0.0
        humidity = num(h.get("humidity"))
        wind_speed = num(h.get("windspeed"))
        wind_gust = num(h.get("windgust"))
        risk = assess_risk(temp, precip, _wind_for_risk(wind_speed, wind_gust), humidity)
        day_name = _day_label(hour_dt.date(), base_day)
        label = _hour_label(hour_dt)
        hourly_risks.append(risk)
        hourly.append({
            "time": hour_dt.isoformat(timespec="minutes"),
            "hour_label": label,
            "day_label": day_name,
            "full_label": f"{day_name}, {label}",
            "temperature": _round(temp),
            "feels_like": _round(num(h.get("feelslike"), temp)),
            "humidity": _round(humidity, 0),
            "precip": _round(precip),
            "precip_prob": _round(num(h.get("precipprob"), 0.0), 0),
            "wind_speed": _round(wind_speed),
            "wind_gust": _round(wind_gust),
            "wind_dir": _round(num(h.get("winddir")), 0),
            "cloud_cover": _round(num(h.get("cloudcover")), 0),
            "uv_index": _round(num(h.get("uvindex"))),
            "conditions": h.get("conditions") or "",
            "icon": h.get("icon") or "cloudy",
            "risk": risk["level"],
            "risk_score": risk["score"],
        })

    # --- Daily records (7 days including today) ------------------------------
    daily = []
    for idx, d in enumerate(days_raw[:7]):
        day_date = _parse_day_date(d.get("datetime"))
        if day_date is None:
            continue
        temp_max = num(d.get("tempmax"), num(d.get("temp")))
        temp_min = num(d.get("tempmin"), num(d.get("temp")))
        precip = num(d.get("precip"), 0.0) or 0.0
        humidity = num(d.get("humidity"))
        wind_speed = num(d.get("windspeed"))
        wind_gust = num(d.get("windgust"))
        risk = assess_risk(temp_max, precip, _wind_for_risk(wind_speed, wind_gust), humidity)
        weekday = "Today" if idx == 0 else ("Tomorrow" if idx == 1 else day_date.strftime("%a"))
        date_label = day_date.strftime("%d %b")
        daily.append({
            "date": day_date.isoformat(),
            "weekday": weekday,
            "date_label": date_label,
            "full_label": f"{weekday}, {date_label}",
            "temp_max": _round(temp_max),
            "temp_min": _round(temp_min),
            "temp": _round(num(d.get("temp"))),
            "feels_like_max": _round(num(d.get("feelslikemax"), temp_max)),
            "humidity": _round(humidity, 0),
            "precip": _round(precip),
            "precip_prob": _round(num(d.get("precipprob"), 0.0), 0),
            "wind_speed": _round(wind_speed),
            "wind_gust": _round(wind_gust),
            "wind_dir": _round(num(d.get("winddir")), 0),
            "uv_index": _round(num(d.get("uvindex"))),
            "sunrise": d.get("sunrise") or "",
            "sunset": d.get("sunset") or "",
            "conditions": d.get("conditions") or "",
            "icon": d.get("icon") or "cloudy",
            "risk": risk,
        })

    if not daily:
        raise WeatherError("The weather service did not return a usable forecast for that place.", 502)

    # --- Current conditions ---------------------------------------------------
    day0 = days_raw[0]
    temp = num(current_raw.get("temp"))
    if temp is None and hourly:
        temp = hourly[0]["temperature"]
    if temp is None:
        temp = num(day0.get("temp"))
    if temp is None:
        raise WeatherError("The weather service did not return current conditions for that place.", 502)

    humidity = num(current_raw.get("humidity"), num(day0.get("humidity")))
    precip_now = num(current_raw.get("precip"), 0.0) or 0.0
    wind_speed_now = num(current_raw.get("windspeed"))
    wind_gust_now = num(current_raw.get("windgust"))
    wind_dir_now = num(current_raw.get("winddir"))
    now_risk = assess_risk(temp, precip_now, _wind_for_risk(wind_speed_now, wind_gust_now), humidity)

    observed_label = _clock_label(now_at_place)
    observed_full = f"{now_at_place.strftime('%d %b')}, {observed_label}"
    current = {
        "observed_at": now_at_place.isoformat(timespec="minutes"),
        "observed_label": observed_label,
        "observed_full": observed_full,
        "temperature": _round(temp),
        "feels_like": _round(num(current_raw.get("feelslike"), temp)),
        "humidity": _round(humidity, 0),
        "precip": _round(precip_now),
        "precip_prob": _round(num(current_raw.get("precipprob"), 0.0), 0),
        "wind_speed": _round(wind_speed_now),
        "wind_gust": _round(wind_gust_now),
        "wind_dir": _round(wind_dir_now, 0),
        "wind_dir_text": compass_text(wind_dir_now),
        "cloud_cover": _round(num(current_raw.get("cloudcover"), num(day0.get("cloudcover"))), 0),
        "pressure": _round(num(current_raw.get("pressure"), num(day0.get("pressure"))), 0),
        "visibility": _round(num(current_raw.get("visibility"), num(day0.get("visibility")))),
        "uv_index": _round(num(current_raw.get("uvindex"), num(day0.get("uvindex")))),
        "dew_point": _round(num(current_raw.get("dew"), num(day0.get("dew")))),
        "conditions": current_raw.get("conditions") or day0.get("conditions") or "",
        "icon": current_raw.get("icon") or day0.get("icon") or "cloudy",
        "sunrise": current_raw.get("sunrise") or day0.get("sunrise") or "",
        "sunset": current_raw.get("sunset") or day0.get("sunset") or "",
        "high": _round(num(day0.get("tempmax"))),
        "low": _round(num(day0.get("tempmin"))),
        "day_conditions": day0.get("conditions") or "",
        "risk": now_risk,
    }

    if not hourly and not notice:
        notice = "Hourly forecast is temporarily unavailable, so the next-24-hour risk is not shown."

    # --- Risk summaries -------------------------------------------------------
    next_24h = None
    if hourly:
        peak_idx = max(range(len(hourly)), key=lambda i: (hourly_risks[i]["points"], -i))
        peak = hourly[peak_idx]
        base = _compact_risk(hourly_risks[peak_idx])
        if base["points"] > 0:
            base["summary"] = f"Highest risk is around {peak['full_label']}."
            base["peak_time"] = peak["time"]
            base["peak_label"] = peak["full_label"]
        else:
            base["summary"] = "No risk rule is triggered in the next 24 hours \u2014 conditions stay within safe limits."
            base["peak_time"] = None
            base["peak_label"] = None
        next_24h = base

    worst_idx = max(range(len(daily)), key=lambda i: (daily[i]["risk"]["points"], -i))
    worst_day = daily[worst_idx]
    next_7d = _compact_risk(worst_day["risk"])
    next_7d["peak_date"] = worst_day["date"]
    next_7d["peak_label"] = worst_day["full_label"]
    if next_7d["points"] > 0:
        next_7d["summary"] = f"Highest risk day is {worst_day['full_label']}."
    else:
        next_7d["summary"] = "All 7 days stay within safe limits \u2014 no risk rule is triggered."

    candidates = [next_7d, current["risk"]]
    if next_24h:
        candidates.append(next_24h)
    worst_overall = max(candidates, key=lambda r: (r["points"], r["score"]))
    overall = {
        "level": worst_overall["level"],
        "score": worst_overall["score"],
        "points": worst_overall["points"],
    }

    resolved = data.get("resolvedAddress") or query
    if is_coords:
        name = "Your location"
        query_label = query
    else:
        name = resolved
        query_label = query

    return {
        "place": {
            "name": name,
            "query": query_label,
            "resolved": resolved,
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "timezone": data.get("timezone") or "",
            "is_coords": is_coords,
        },
        "current": current,
        "hourly": hourly,
        "daily": daily,
        "risk": {
            "next_24h": next_24h,
            "next_7d": next_7d,
            "overall": overall,
            "rules": RULES,
        },
        "source": {
            "provider": PROVIDER,
            "attribution": ATTRIBUTION,
            "url": PROVIDER_URL,
        },
        "fetched_at": now_utc.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "cache_seconds": CACHE_TTL,
        "notice": notice,
    }


# ---------------------------------------------------------------------------
# Small in-memory cache (per warm serverless instance) + request handler
# ---------------------------------------------------------------------------
def _cache_get(key):
    entry = _cache.get(key)
    if not entry:
        return None
    if entry[0] <= time.time():
        _cache.pop(key, None)
        return None
    return entry[1]


def _cache_set(key, payload):
    if len(_cache) >= CACHE_MAX:
        now = time.time()
        for expired in [k for k, v in _cache.items() if v[0] <= now]:
            _cache.pop(expired, None)
        while len(_cache) >= CACHE_MAX:
            oldest = min(_cache, key=lambda k: _cache[k][0])
            _cache.pop(oldest, None)
    _cache[key] = (time.time() + CACHE_TTL, payload)


def handle_request(query_string):
    """Return (status_code, payload, cache_control) for a GET /api/weather call."""
    try:
        query, is_coords, cache_key = parse_query(query_string)
        cached = _cache_get(cache_key)
        if cached is not None:
            out = dict(cached)
            out["cached"] = True
            return 200, out, CACHE_HEADER
        payload = build_forecast(query, is_coords)
        _cache_set(cache_key, payload)
        out = dict(payload)
        out["cached"] = False
        return 200, out, CACHE_HEADER
    except WeatherError as exc:
        return exc.status, {"error": exc.message}, "no-store"
    except Exception:
        return 500, {"error": "Something went wrong while loading the weather. Please try again."}, "no-store"


class handler(BaseHandler):
    def do_GET(self):
        query_string = urllib.parse.urlparse(self.path).query
        status, payload, cache_control = handle_request(query_string)
        reply(self, status, payload, cache=cache_control)
