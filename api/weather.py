"""Live weather, hourly + 7-day forecast and rule-based future risk.

Data source: Google Weather API (currentConditions, forecast/hours and
forecast/days), called with the server-side GOOGLE_WEATHER_API_KEY environment
variable. Place names are turned into coordinates with the Google Geocoding API
(v4) using the same key. That combination also works with a no-billing Maps
Demo Key. The key never reaches the browser.

Google bills each endpoint call separately. To stay near the free monthly
allowance, current conditions are fetched on every refresh (every 5 minutes),
while the hourly forecast is cached for one hour and the daily forecast for
three hours. The finished response is cached for 250 seconds in memory and 270
seconds at the Vercel edge.

A manual "Refresh now" click sends &fresh=1. That skips the response cache and
fetches current conditions again (the short hourly/daily caches are reused) and
is returned with "no-store" so the edge never keeps it.

Air quality (CPCB AQI) comes from the separate, optional Open-Meteo Air Quality
API (CAMS model data, no key needed; see air_quality.py). It is cached for 30
minutes per place and a failure there never blocks the weather response.
Simple health, transport and logistics precautions are built from the current
reading, the next 24 hours of the forecast and the AQI.

All display times are for the selected place's clock.
"""
import gzip
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from shared import (  # noqa: E402
    ATTRIBUTION, MAPS_ATTRIBUTION, MAPS_URL, PROVIDER, PROVIDER_URL, RULES,
    BaseHandler, assess_risk, compass_text, num, reply,
)
from air_quality import build_precautions, fetch_air_quality  # noqa: E402

WEATHER_BASE = "https://weather.googleapis.com/v1/"
GEOCODE_BASE = "https://geocode.googleapis.com/v4/geocode/address/"
KEY_ENV = "GOOGLE_WEATHER_API_KEY"
REFRESH_SECONDS = 300           # the page refreshes itself every 5 minutes
CACHE_TTL = 250                 # full response, in memory
EDGE_CACHE_SECONDS = 270        # full response, Vercel edge
CACHE_HEADER = "public, max-age=0, s-maxage=%d" % EDGE_CACHE_SECONDS
FRESH_HEADER = "no-store"       # manual ?fresh=1 responses are never edge-cached
CACHE_MAX = 128
HOURLY_TTL = 3600               # hourly forecast: one call per place per hour
DAILY_TTL = 3 * 3600            # daily forecast: one call per place per 3 hours
GEOCODE_TTL = 24 * 3600         # place name -> coordinates
MAX_PLACE_LENGTH = 100

_cache = {}
_hourly_cache = {}
_daily_cache = {}
_geocode_cache = {}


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
# Small TTL caches (per warm serverless instance)
# ---------------------------------------------------------------------------
def _ttl_get(store, key):
    entry = store.get(key)
    if not entry:
        return None
    if entry[0] <= time.time():
        store.pop(key, None)
        return None
    return entry[1]


def _ttl_set(store, key, value, ttl, max_items=CACHE_MAX):
    if len(store) >= max_items:
        now = time.time()
        for expired in [k for k, v in store.items() if v[0] <= now]:
            store.pop(expired, None)
        while len(store) >= max_items:
            oldest = min(store, key=lambda k: store[k][0])
            store.pop(oldest, None)
    store[key] = (time.time() + ttl, value)


# ---------------------------------------------------------------------------
# Google Weather / Geocoding calls
# ---------------------------------------------------------------------------
def _api_key():
    key = (os.environ.get(KEY_ENV) or "").strip()
    if not key:
        raise WeatherError(
            "Live weather is not set up yet: the server is missing its Google Weather API key.",
            503,
        )
    return key


def _google_json(url, params):
    query = dict(params)
    query["key"] = _api_key()
    return _http_json(url + "?" + urllib.parse.urlencode(query))


def _error_from_http(status, body_text):
    text = body_text or ""
    low = text.lower()
    try:
        payload = json.loads(text)
    except ValueError:
        payload = None
    if isinstance(payload, dict):
        err = payload.get("error")
        if isinstance(err, dict):
            low += " " + str(err.get("status") or "").lower()
            low += " " + str(err.get("message") or "").lower()

    if (
        status in (401, 403)
        or "api key" in low
        or "api_key_invalid" in low
        or "permission_denied" in low
        or "not enabled" in low
        or "not authorized" in low
        or "has not been used" in low
        or "disabled" in low
        or "service_disabled" in low
    ):
        return WeatherError(
            "The Google weather service key was rejected or its APIs are not enabled. "
            "Check the server's Google Weather API setup.",
            503,
        )
    if status == 429 or "resource_exhausted" in low or "quota" in low:
        return WeatherError(
            "The weather service request limit was reached. Please try again later.",
            429,
        )
    if status == 400:
        if any(word in low for word in ("location", "latitude", "longitude")):
            return WeatherError(
                "That location was not accepted. Please try a different place.",
                400,
            )
        return WeatherError(
            "The weather service did not accept that request. Please try a different place.",
            400,
        )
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
        with urllib.request.urlopen(request, timeout=20) as response:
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
        raise WeatherError(
            "The weather service sent an unexpected response. Please try again.", 502
        ) from None
    if not isinstance(data, dict):
        raise WeatherError(
            "The weather service sent an unexpected response. Please try again.", 502
        )
    return data


def _google_pages(path, params, list_key, wanted):
    """Fetch up to `wanted` list items, following nextPageToken if needed."""
    items = []
    token = None
    for _ in range(5):
        query = dict(params)
        if token:
            query["pageToken"] = token
        data = _google_json(WEATHER_BASE + path, query)
        items.extend(x for x in (data.get(list_key) or []) if isinstance(x, dict))
        token = data.get("nextPageToken")
        if not token or len(items) >= wanted:
            break
    return items[:wanted]


def _fetch_current(lat, lon):
    return _google_json(
        WEATHER_BASE + "currentConditions:lookup",
        {
            "location.latitude": f"{lat:.6f}",
            "location.longitude": f"{lon:.6f}",
            "unitsSystem": "METRIC",
            "languageCode": "en",
        },
    )


def _fetch_hourly(lat, lon):
    cache_key = f"{lat:.3f},{lon:.3f}"
    cached = _ttl_get(_hourly_cache, cache_key)
    if cached is not None:
        return cached
    hours = _google_pages(
        "forecast/hours:lookup",
        {
            "location.latitude": f"{lat:.6f}",
            "location.longitude": f"{lon:.6f}",
            "hours": 24,
            "pageSize": 24,
            "unitsSystem": "METRIC",
            "languageCode": "en",
        },
        "forecastHours",
        24,
    )
    offset = None
    if hours:
        offset = _parse_offset(((hours[0].get("displayDateTime") or {}).get("utcOffset")))
    out = (hours, offset)
    # Expire when the place's clock reaches the next hour, so the cached list
    # never starts with an hour that has already passed. Fall back to the
    # normal TTL when the offset is unknown.
    ttl = HOURLY_TTL
    if offset is not None:
        local_now = datetime.now(timezone.utc) + timedelta(seconds=offset)
        ttl = max(60, 3600 - (local_now.minute * 60 + local_now.second))
    _ttl_set(_hourly_cache, cache_key, out, ttl)
    return out


def _fetch_daily(lat, lon, offset=None):
    cache_key = f"{lat:.3f},{lon:.3f}"
    cached = _ttl_get(_daily_cache, cache_key)
    if cached is not None:
        return cached
    days = _google_pages(
        "forecast/days:lookup",
        {
            "location.latitude": f"{lat:.6f}",
            "location.longitude": f"{lon:.6f}",
            "days": 7,
            "pageSize": 7,
            "unitsSystem": "METRIC",
            "languageCode": "en",
        },
        "forecastDays",
        7,
    )
    # Never keep yesterday's list past the place's local midnight, or "Today"
    # would point at the wrong date.
    ttl = DAILY_TTL
    if offset is not None:
        local_now = datetime.now(timezone.utc) + timedelta(seconds=offset)
        midnight = (local_now + timedelta(days=1)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        ttl = min(DAILY_TTL, max(60, int((midnight - local_now).total_seconds())))
    _ttl_set(_daily_cache, cache_key, days, ttl)
    return days


def _geocode(place):
    """Turn a place name into (lat, lon, formatted address) with Geocoding API v4.

    v4 is used instead of the older geocode/json endpoint because it works with
    a no-billing Maps Demo Key as well as a standard billing-enabled key.
    """
    cache_key = " ".join(place.lower().split())
    cached = _ttl_get(_geocode_cache, cache_key)
    if cached is not None:
        return cached

    url = GEOCODE_BASE + urllib.parse.quote(place, safe="")
    data = _google_json(url, {"languageCode": "en"})

    results = [r for r in (data.get("results") or []) if isinstance(r, dict)]
    if not results:
        raise WeatherError(
            "We couldn't find that place. Check the spelling or add the state and country "
            "(for example: \"Basuragadi, Hyderabad, India\").",
            404,
        )
    first = results[0]
    location = first.get("location") or {}
    lat, lon = num(location.get("latitude")), num(location.get("longitude"))
    if lat is None or lon is None or not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        raise WeatherError(
            "The weather service did not return a usable location for that place.", 502
        )

    resolved = first.get("formattedAddress") or place
    out = (lat, lon, resolved)
    _ttl_set(_geocode_cache, cache_key, out, GEOCODE_TTL)
    return out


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


def _clock_label_seconds(moment):
    """Exact clock time including seconds (used for 'Updated ... local time')."""
    hour12 = moment.hour % 12 or 12
    suffix = "AM" if moment.hour < 12 else "PM"
    return f"{hour12}:{moment.minute:02d}:{moment.second:02d} {suffix}"


def _day_label(day, base_day):
    if day == base_day:
        return "Today"
    if day == base_day + timedelta(days=1):
        return "Tomorrow"
    return day.strftime("%a")


def _display_datetime(info):
    try:
        return datetime(
            int(info["year"]), int(info["month"]), int(info["day"]), int(info["hours"])
        )
    except (KeyError, TypeError, ValueError):
        return None


def _display_date(info):
    try:
        return date(int(info["year"]), int(info["month"]), int(info["day"]))
    except (KeyError, TypeError, ValueError):
        return None


def _parse_google_utc(raw):
    text = str(raw or "")
    if len(text) < 19:
        return None
    try:
        return datetime.strptime(text[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _parse_offset(raw):
    text = str(raw or "").strip()
    if not text:
        return None
    sign = -1 if text.startswith("-") else 1
    digits = text.lstrip("+-").rstrip("sS")
    try:
        return sign * int(float(digits))
    except ValueError:
        return None


def _local_clock(raw, offset_seconds):
    moment = _parse_google_utc(raw)
    if moment is None:
        return ""
    local = moment + timedelta(seconds=offset_seconds or 0)
    return local.strftime("%H:%M")


def _zone_offset(tz_id, utc_dt):
    try:
        from zoneinfo import ZoneInfo

        offset = utc_dt.astimezone(ZoneInfo(tz_id)).utcoffset()
        return int(offset.total_seconds()) if offset is not None else None
    except Exception:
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
# Google response helpers
# ---------------------------------------------------------------------------
def _temp(obj, default=None):
    if not isinstance(obj, dict):
        return default
    return num(obj.get("degrees"), default)


def _wind_speed(wind, default=None):
    if not isinstance(wind, dict):
        return default
    return num((wind.get("speed") or {}).get("value"), default)


def _wind_gust(wind, default=None):
    if not isinstance(wind, dict):
        return default
    return num((wind.get("gust") or {}).get("value"), default)


def _wind_dir(wind, default=None):
    if not isinstance(wind, dict):
        return default
    return num((wind.get("direction") or {}).get("degrees"), default)


def _precip_amount(block):
    if not isinstance(block, dict):
        return 0.0
    return num((block.get("qpf") or {}).get("quantity"), 0.0) or 0.0


def _precip_prob(block):
    if not isinstance(block, dict):
        return 0.0
    return num((block.get("probability") or {}).get("percent"), 0.0) or 0.0


def _icon_name(condition_type, is_daytime=True):
    """Map a Google weather-condition code to the icon names app.js understands."""
    code = str(condition_type or "").upper()
    suffix = "-day" if is_daytime else "-night"
    if "THUNDER" in code:
        return "thunderstorm" + suffix
    if any(word in code for word in ("SNOW", "SLEET", "HAIL", "ICE")):
        return "snow" + suffix
    if "STORM" in code:
        return "thunderstorm" + suffix
    if "SHOWER" in code:
        return "showers" + suffix
    if "RAIN" in code or "DRIZZLE" in code:
        return "rain" + suffix
    if any(word in code for word in ("FOG", "HAZE", "MIST")):
        return "fog" + suffix
    if "WIND" in code:
        return "wind" + suffix
    if "PARTLY" in code:
        return "partly-cloudy" + suffix
    if "CLEAR" in code or "SUN" in code:
        return "clear" + suffix
    return "cloudy" + suffix


def _condition(obj, is_daytime=None):
    if not isinstance(obj, dict):
        return "", "cloudy"
    wc = obj.get("weatherCondition") or {}
    desc = ((wc.get("description") or {}).get("text") or "").strip()
    if is_daytime is None:
        is_daytime = bool(obj.get("isDaytime", True))
    return desc, _icon_name(wc.get("type"), is_daytime)


def _day_parts(item):
    """Return the combined daytime/nighttime values used for a daily record."""
    day = item.get("daytimeForecast") or {}
    night = item.get("nighttimeForecast") or {}
    full = item.get("fullDayForecast") or {}

    if full:
        return {
            "main": full,
            "precip": _precip_amount(full.get("precipitation")),
            "precip_prob": _precip_prob(full.get("precipitation")),
            "humidity": num(full.get("relativeHumidity")),
            "wind_speed": _wind_speed(full.get("wind")),
            "wind_gust": _wind_gust(full.get("wind")),
            "wind_dir": _wind_dir(full.get("wind")),
            "uv": num(full.get("uvIndex")),
        }

    speeds = [v for v in (_wind_speed(day.get("wind")), _wind_speed(night.get("wind")))
              if v is not None]
    gusts = [v for v in (_wind_gust(day.get("wind")), _wind_gust(night.get("wind")))
             if v is not None]
    return {
        "main": day,
        "precip": _precip_amount(day.get("precipitation")) + _precip_amount(night.get("precipitation")),
        "precip_prob": max(
            _precip_prob(day.get("precipitation")), _precip_prob(night.get("precipitation"))
        ),
        "humidity": num(day.get("relativeHumidity"), num(night.get("relativeHumidity"))),
        "wind_speed": max(speeds) if speeds else None,
        "wind_gust": max(gusts) if gusts else None,
        "wind_dir": _wind_dir(day.get("wind"), _wind_dir(night.get("wind"))),
        "uv": num(day.get("uvIndex"), num(night.get("uvIndex"))),
    }


# ---------------------------------------------------------------------------
# Building the payload from Google Weather responses
# ---------------------------------------------------------------------------
def build_forecast(query, is_coords=False):
    now_utc = datetime.now(timezone.utc)

    if is_coords:
        try:
            lat_text, lon_text = query.split(",", 1)
            lat, lon = float(lat_text), float(lon_text)
        except (TypeError, ValueError):
            raise WeatherError("Location coordinates are not valid.", 400) from None
        resolved = query
    else:
        lat, lon, resolved = _geocode(query)

    current_raw = _fetch_current(lat, lon)
    if not isinstance(current_raw, dict) or not current_raw:
        raise WeatherError(
            "The weather service did not return current conditions for that place.", 502
        )

    tz_id = ((current_raw.get("timeZone") or {}).get("id") or "").strip()

    try:
        hours_raw, offset = _fetch_hourly(lat, lon)
    except WeatherError:
        hours_raw, offset = [], None

    if offset is None:
        offset = _zone_offset(tz_id, now_utc)
    if offset is None:
        offset = 0

    days_raw = _fetch_daily(lat, lon, offset)
    if not days_raw:
        raise WeatherError(
            "The weather service did not return a forecast for that place. Please try again.",
            502,
        )

    local_now = (now_utc + timedelta(seconds=offset)).replace(tzinfo=None)
    refreshed_at = local_now.replace(microsecond=0)
    local_today = refreshed_at.date()

    current_time = _parse_google_utc(current_raw.get("currentTime")) or now_utc
    observed_at = (current_time + timedelta(seconds=offset)).replace(tzinfo=None)

    # --- Hourly records (Google starts at the current hour) ------------------
    hourly = []
    hourly_risks = []
    for item in hours_raw:
        if len(hourly) >= 24:
            break
        hour_dt = _display_datetime(item.get("displayDateTime") or {})
        if hour_dt is None:
            continue
        temp = _temp(item.get("temperature"))
        if temp is None:
            continue
        precip = _precip_amount(item.get("precipitation"))
        humidity = num(item.get("relativeHumidity"))
        wind = item.get("wind") or {}
        wind_speed = _wind_speed(wind)
        wind_gust = _wind_gust(wind)
        risk = assess_risk(temp, precip, _wind_for_risk(wind_speed, wind_gust), humidity)
        day_name = _day_label(hour_dt.date(), local_today)
        label = _hour_label(hour_dt)
        conditions, icon = _condition(item)
        hourly_risks.append(risk)
        hourly.append({
            "time": hour_dt.isoformat(timespec="minutes"),
            "hour_label": label,
            "day_label": day_name,
            "full_label": f"{day_name}, {label}",
            "temperature": _round(temp),
            "feels_like": _round(_temp(item.get("feelsLikeTemperature"), temp)),
            "humidity": _round(humidity, 0),
            "precip": _round(precip),
            "precip_prob": _round(_precip_prob(item.get("precipitation")), 0),
            "wind_speed": _round(wind_speed),
            "wind_gust": _round(wind_gust),
            "wind_dir": _round(_wind_dir(wind), 0),
            "cloud_cover": _round(num(item.get("cloudCover")), 0),
            "uv_index": _round(num(item.get("uvIndex"))),
            "conditions": conditions,
            "icon": icon,
            "risk": risk["level"],
            "risk_score": risk["score"],
        })

    # --- Daily records (first 7 days including today) ------------------------
    daily = []
    for item in days_raw[:7]:
        day_date = _display_date(item.get("displayDate") or {})
        if day_date is None:
            continue
        parts = _day_parts(item)
        temp_max = _temp(item.get("maxTemperature"))
        temp_min = _temp(item.get("minTemperature"))
        if temp_max is None and temp_min is None:
            continue
        precip = parts["precip"]
        humidity = parts["humidity"]
        wind_speed = parts["wind_speed"]
        wind_gust = parts["wind_gust"]
        risk = assess_risk(temp_max, precip, _wind_for_risk(wind_speed, wind_gust), humidity)
        weekday = _day_label(day_date, local_today)
        date_label = day_date.strftime("%d %b")
        conditions, icon = _condition(parts["main"], True)
        sun = item.get("sunEvents") or {}
        mean_temp = None
        if temp_max is not None and temp_min is not None:
            mean_temp = (temp_max + temp_min) / 2
        elif temp_max is not None:
            mean_temp = temp_max
        elif temp_min is not None:
            mean_temp = temp_min
        daily.append({
            "date": day_date.isoformat(),
            "weekday": weekday,
            "date_label": date_label,
            "full_label": f"{weekday}, {date_label}",
            "temp_max": _round(temp_max),
            "temp_min": _round(temp_min),
            "temp": _round(mean_temp),
            "feels_like_max": _round(_temp(item.get("feelsLikeMaxTemperature"), temp_max)),
            "humidity": _round(humidity, 0),
            "precip": _round(precip),
            "precip_prob": _round(parts["precip_prob"], 0),
            "wind_speed": _round(wind_speed),
            "wind_gust": _round(wind_gust),
            "wind_dir": _round(parts["wind_dir"], 0),
            "uv_index": _round(parts["uv"]),
            "sunrise": _local_clock(sun.get("sunriseTime"), offset),
            "sunset": _local_clock(sun.get("sunsetTime"), offset),
            "conditions": conditions,
            "icon": icon,
            "risk": risk,
        })

    if not daily:
        raise WeatherError(
            "The weather service did not return a usable forecast for that place.", 502
        )

    # --- Current conditions (the live reading that matches the Google app) ---
    day0 = days_raw[0] if days_raw else {}
    day0_parts = _day_parts(day0)
    day0_sun = day0.get("sunEvents") or {}

    now_temp = _temp(current_raw.get("temperature"))
    if now_temp is None:
        now_temp = _temp(day0.get("maxTemperature"))
    if now_temp is None:
        raise WeatherError(
            "The weather service did not return current conditions for that place.", 502
        )

    now_feels = _temp(current_raw.get("feelsLikeTemperature"), now_temp)
    humidity_now = num(current_raw.get("relativeHumidity"), day0_parts["humidity"])
    precip_now = _precip_amount(current_raw.get("precipitation"))
    wind = current_raw.get("wind") or {}
    wind_speed_now = _wind_speed(wind)
    wind_gust_now = _wind_gust(wind)
    wind_dir_now = _wind_dir(wind)
    conditions_now, icon_now = _condition(current_raw)
    now_risk = assess_risk(
        now_temp, precip_now, _wind_for_risk(wind_speed_now, wind_gust_now), humidity_now
    )

    updated_label = _clock_label_seconds(refreshed_at)
    observed_label = _clock_label(observed_at)
    current = {
        "updated_at": refreshed_at.isoformat(timespec="seconds"),
        "updated_label": updated_label,
        "updated_full": f"{refreshed_at.strftime('%d %b')}, {updated_label}",
        "observed_at": observed_at.isoformat(timespec="minutes"),
        "observed_label": observed_label,
        "observed_full": f"{observed_at.strftime('%d %b')}, {observed_label}",
        "temperature": _round(now_temp),
        "temperature_source": "current_conditions",
        "latest_reading": _round(now_temp),
        "feels_like": _round(now_feels),
        "humidity": _round(humidity_now, 0),
        "precip": _round(precip_now),
        "precip_prob": _round(_precip_prob(current_raw.get("precipitation")), 0),
        "wind_speed": _round(wind_speed_now),
        "wind_gust": _round(wind_gust_now),
        "wind_dir": _round(wind_dir_now, 0),
        "wind_dir_text": compass_text(wind_dir_now),
        "cloud_cover": _round(num(current_raw.get("cloudCover")), 0),
        "pressure": _round(
            num((current_raw.get("airPressure") or {}).get("meanSeaLevelMillibars")), 0
        ),
        "visibility": _round(num((current_raw.get("visibility") or {}).get("distance"))),
        "uv_index": _round(num(current_raw.get("uvIndex"))),
        "dew_point": _round(_temp(current_raw.get("dewPoint"))),
        "conditions": conditions_now,
        "icon": icon_now,
        "sunrise": _local_clock(day0_sun.get("sunriseTime"), offset),
        "sunset": _local_clock(day0_sun.get("sunsetTime"), offset),
        "high": _round(_temp(day0.get("maxTemperature"))),
        "low": _round(_temp(day0.get("minTemperature"))),
        "day_conditions": _condition(day0_parts["main"], True)[0],
        "risk": now_risk,
    }

    # Air quality is optional: fetch it after the weather is built and never let
    # a failure there stop the weather response.
    try:
        air = fetch_air_quality(lat, lon)
    except Exception:
        air = None
    try:
        precautions = build_precautions(current, hourly, air)
    except Exception:
        precautions = None

    notice = (
        "" if hourly
        else "Hourly forecast is temporarily unavailable, so the next-24-hour risk is not shown."
    )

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
            base["summary"] = (
                "No risk rule is triggered in the next 24 hours \u2014 conditions stay within "
                "safe limits."
            )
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

    name = "Your location" if is_coords else resolved

    return {
        "place": {
            "name": name,
            "query": query,
            "resolved": resolved,
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "timezone": tz_id,
            "is_coords": is_coords,
        },
        "current": current,
        "hourly": hourly,
        "daily": daily,
        "air": air,
        "precautions": precautions,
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
            "maps_attribution": MAPS_ATTRIBUTION,
            "maps_url": MAPS_URL,
        },
        "fetched_at": now_utc.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "refresh_seconds": REFRESH_SECONDS,
        "cache_seconds": CACHE_TTL,
        "notice": notice,
    }


# ---------------------------------------------------------------------------
# Response cache + request handler
# ---------------------------------------------------------------------------
def _cache_get(key):
    return _ttl_get(_cache, key)


def _cache_set(key, payload):
    _ttl_set(_cache, key, payload, CACHE_TTL)


def _wants_fresh(query_string):
    """True when the caller asked for a manual refresh (?fresh=1)."""
    params = urllib.parse.parse_qs(query_string or "")
    return (params.get("fresh") or [""])[0].strip().lower() in ("1", "true", "yes")


def handle_request(query_string):
    """Return (status_code, payload, cache_control) for a GET /api/weather call."""
    try:
        fresh = _wants_fresh(query_string)
        query, is_coords, cache_key = parse_query(query_string)
        if not fresh:
            cached = _cache_get(cache_key)
            if cached is not None:
                out = dict(cached)
                out["cached"] = True
                return 200, out, CACHE_HEADER
        # Manual refresh (or a cache miss): ask Google Weather right now.
        payload = build_forecast(query, is_coords)
        _cache_set(cache_key, payload)
        out = dict(payload)
        out["cached"] = False
        # A manual refresh is never stored at the edge, so every click gets a new build.
        return 200, out, (FRESH_HEADER if fresh else CACHE_HEADER)
    except WeatherError as exc:
        return exc.status, {"error": exc.message}, "no-store"
    except Exception:
        return 500, {"error": "Something went wrong while loading the weather. Please try again."}, "no-store"


class handler(BaseHandler):
    def do_GET(self):
        query_string = urllib.parse.urlparse(self.path).query
        status, payload, cache_control = handle_request(query_string)
        reply(self, status, payload, cache=cache_control)
