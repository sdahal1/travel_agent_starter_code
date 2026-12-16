"""Optional live lookups. No tool can book a ticket or change a reservation.

The catalog is an app-specific integration. Set RESTAURANT_CATALOG_URL to its
public HTTPS endpoint. We send GET with city, country, venue and day (YYYY-MM-DD)
and, if configured, RESTAURANT_CATALOG_API_KEY as a Bearer token. Return a JSON
object with those same four strings plus menu, availability and source (a public
HTTPS link). Rejecting a mismatched reply keeps another day's tables out of the trip.
"""

from datetime import date, datetime, timedelta, timezone
from functools import wraps
from http.client import HTTPSConnection
import json
import math
import os
import re
from urllib.parse import parse_qsl, unquote_plus, urlencode, urlsplit

from agents import RunContextWrapper, function_tool

from planner_tools import State


PLACES = "https://places.googleapis.com/v1/places:searchText"
EVENTS = "https://app.ticketmaster.com/discovery/v2/events.json"
GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST = "https://api.open-meteo.com/v1/forecast"
MAX_BYTES = 256 * 1024
FALLBACK = "No verified result from this lookup. Try web search for the confirmed place and date."
KEYS = ("GOOGLE_PLACES_API_KEY", "RESTAURANT_CATALOG_API_KEY", "TICKETMASTER_API_KEY")


def _setting(name):
    return os.getenv(name, "").strip()


def _public_link(url):
    # A source must be a public HTTPS page. Never pass on embedded login details.
    if not isinstance(url, str) or len(url) > 1500 or re.search(r"[\s\\\x00-\x1f]", url):
        return False
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        if parsed.scheme != "https" or parsed.username is not None or parsed.port not in (None, 443):
            return False
        if not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,63}", host):
            return False
        if host.endswith((".localhost", ".local", ".internal", ".invalid", ".example", ".test")):
            return False
        return not any(re.search(r"key|token|auth|secret|signature|password", name, re.I)
                       for name, _ in parse_qsl(parsed.query, keep_blank_values=True))
    except ValueError:
        return False


def _catalog_endpoint():
    # Only the operator sets this endpoint. A student or model supplies no URLs.
    url = _setting("RESTAURANT_CATALOG_URL")
    return url if _public_link(url) and "?" not in url and "#" not in url else ""


def _request(endpoint, *, params=None, headers=None, body=None):
    # Direct HTTPS, no redirects or request logging. Ticketmaster authenticates by query string.
    parsed = urlsplit(endpoint)
    path = (parsed.path or "/") + ("?" + urlencode(params) if params else "")
    connection = HTTPSConnection(parsed.hostname, timeout=6)
    try:
        connection.set_debuglevel(0)
        fields = {"Accept": "application/json", "Accept-Encoding": "identity", **(headers or {})}
        data = None
        if body is not None:
            fields["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")
        connection.request("POST" if data else "GET", path, body=data, headers=fields)
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError("No usable listing")
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("Response too large")
        return json.loads(raw)
    finally:
        connection.close()


def _safe_lookup(lookup):
    # Catch failures before they reach SDK logs. HTTP errors can contain private URLs.
    @wraps(lookup)
    def call(ctx, *args, **kwargs):
        try:
            return lookup(ctx, *args, **kwargs)
        except Exception:
            return FALLBACK
    return call


def _publish(ctx, role, provider, records):
    # Share only selected fields, never a provider's full reply or request URL.
    rows = [r for r in records if _public_link(r.get("source"))][:3]
    if not rows:
        return FALLBACK
    result = json.dumps({"provider": provider, "results": rows}, ensure_ascii=False, allow_nan=False)
    # Drop any response that echoed a private key, including a URL-encoded value.
    if any(key and (key in result or key in unquote_plus(result)) for key in map(_setting, KEYS)):
        return FALLBACK
    for row in rows:
        ctx.context.sources.setdefault(role, set()).add(row["source"])
    return result


def _text(value):
    # Limit what travels from a provider to the model and from a model to an API.
    if not isinstance(value, str) or not value.strip() or len(value) > 120:
        raise ValueError("Supply a short search term")
    return value.strip()


def _day(trip, day):
    requested = date.fromisoformat(day)
    if requested.isoformat() != day or not trip.start_date <= requested <= trip.end_date:
        raise ValueError("Use a YYYY-MM-DD date inside the confirmed trip")
    return requested


def _country_code(name):
    # For other countries compare the full name in the provider response.
    aliases = {"united kingdom": "GB", "uk": "GB", "great britain": "GB", "england": "GB",
               "united states": "US", "united states of america": "US", "usa": "US"}
    return aliases.get(name.casefold(), name.upper() if len(name) == 2 else "")


def _matches(trip, city, country, code=""):
    if city.casefold() != trip.area.casefold():
        return False
    expected = _country_code(trip.country)
    if expected:
        return expected == (code.upper() or _country_code(country))
    return trip.country.casefold() == country.casefold()


def _places_for(role):
    # Bind the role in Python. The model cannot credit a source to another agent.
    @function_tool
    @_safe_lookup
    def google_places(ctx: RunContextWrapper[State], query: str) -> str:
        """Find venue names and addresses in the confirmed city. Check dated hours separately."""
        trip = ctx.context.trip
        body = {"textQuery": f"{_text(query)} in {trip.area}, {trip.country}", "pageSize": 5,
                "languageCode": "en"}
        if role == "Restaurants":
            body.update(includedType="restaurant", strictTypeFiltering=True)
        data = _request(PLACES, body=body, headers={
            "X-Goog-Api-Key": _setting("GOOGLE_PLACES_API_KEY"),
            "X-Goog-FieldMask": (
                "places.displayName,places.formattedAddress,places.addressComponents,places.googleMapsUri"
            ),
        })
        rows = []
        for place in data.get("places", [])[:5]:
            parts = place["addressComponents"]
            country = next((p for p in parts if "country" in p["types"]), {})
            cities = [p["longText"] for p in parts if {"locality", "postal_town"} & set(p["types"])]
            if not any(_matches(trip, city, country.get("longText", ""), country.get("shortText", ""))
                       for city in cities):
                continue
            link = place["googleMapsUri"]
            maps = urlsplit(link)
            if maps.hostname not in {"maps.google.com", "maps.app.goo.gl"} and not (
                maps.hostname == "www.google.com" and maps.path.startswith("/maps")
            ):
                continue
            rows.append({"venue": _text(place["displayName"]["text"]),
                         "address": _text(place["formattedAddress"]), "source": link})
        return _publish(ctx, role, "Google Maps", rows)
    return google_places


@function_tool
@_safe_lookup
def restaurant_catalog(ctx: RunContextWrapper[State], venue: str, day: str) -> str:
    """Check one restaurant's menu and table availability on a trip date (YYYY-MM-DD)."""
    trip = ctx.context.trip
    _day(trip, day)
    endpoint = _catalog_endpoint()
    if not endpoint:
        return FALLBACK
    key = _setting("RESTAURANT_CATALOG_API_KEY")
    params = {"city": trip.area, "country": trip.country, "venue": _text(venue), "day": day}
    data = _request(endpoint, params=params, headers={"Authorization": f"Bearer {key}"} if key else {})
    if any(data[k].casefold() != v.casefold() for k, v in params.items()):
        return FALLBACK
    # Publish the matching menu excerpt only. No reservation action is provided.
    if not isinstance(data["menu"], str) or not data["menu"].strip():
        return FALLBACK
    return _publish(ctx, "Restaurants", "Restaurant catalog API", [{
        "venue": params["venue"], "day": day, "menu": data["menu"][:500],
        "availability": _text(data["availability"]), "source": data["source"],
    }])


@function_tool
@_safe_lookup
def ticketmaster(ctx: RunContextWrapper[State], keyword: str, day: str) -> str:
    """Find shows by keyword on a local trip date (YYYY-MM-DD). Prices may be unavailable."""
    trip = ctx.context.trip
    _day(trip, day)
    params = {"city": trip.area, "keyword": _text(keyword), "size": 5,
              "localStartDateTime": f"{day}T00:00:00,{day}T23:59:59",
              "apikey": _setting("TICKETMASTER_API_KEY")}
    country = _country_code(trip.country)
    if country:
        params["countryCode"] = country
    data = _request(EVENTS, params=params)
    rows = []
    for event in data.get("_embedded", {}).get("events", [])[:5]:
        # Check the local date again. A postponed or canceled event is not a suggestion.
        dates = event["dates"]
        if dates["start"].get("localDate") != day or dates["status"]["code"] not in {"onsale", "offsale"}:
            continue
        venues = event["_embedded"]["venues"]
        if len(venues) != 1:
            continue
        venue = venues[0]
        nation = venue["country"]
        if not _matches(trip, venue["city"]["name"], nation.get("name", ""), nation.get("countryCode", "")):
            continue
        time = dates["start"].get("localTime") or ""
        row = {"event": _text(event["name"]), "venue": _text(venue["name"]), "day": day,
               "time": time if re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?", time) else None,
               "status": dates["status"]["code"],
               "source": event["url"]}
        # Never turn an unknown price into a free ticket or convert an unknown currency to pounds.
        for price in event.get("priceRanges", [])[:1]:
            if re.fullmatch(r"[A-Z]{3}", price.get("currency", "")):
                amounts = {k: price[k] for k in ("min", "max")
                           if type(price.get(k)) in (int, float) and math.isfinite(price[k]) and price[k] >= 0}
                if amounts:
                    row["listed_price"] = {"currency": price["currency"], **amounts}
        rows.append(row)
    return _publish(ctx, "Events", "Ticketmaster Discovery API", rows)


@function_tool
@_safe_lookup
def weather(ctx: RunContextWrapper[State], day: str) -> str:
    """Check Open-Meteo's daily forecast for an outdoor visit on a trip date (YYYY-MM-DD)."""
    trip = ctx.context.trip
    requested = _day(trip, day)
    today = datetime.now(timezone.utc).date()
    # Allow for a one-day time zone difference. The API must still return the exact local date.
    if not today - timedelta(days=1) <= requested <= today + timedelta(days=16):
        return "Forecast unavailable for this date. Use web search or check closer to the visit."
    search = {"name": trip.area, "count": 10, "language": "en"}
    if code := _country_code(trip.country):
        search["countryCode"] = code
    data = _request(GEOCODING, params=search)
    matches = [p for p in data.get("results", [])
               if _matches(trip, p["name"], p.get("country", ""), p.get("country_code", ""))
               and p.get("feature_code", "").startswith("PPL")]
    if len(matches) != 1:
        return "Could not identify one destination. Ask for a more precise location or use web search."
    lat, lon = matches[0]["latitude"], matches[0]["longitude"]
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return FALLBACK
    params = {"latitude": lat, "longitude": lon, "timezone": "auto",
              "start_date": day, "end_date": day, "daily": "temperature_2m_max,precipitation_probability_max"}
    daily = _request(FORECAST, params=params)["daily"]
    if daily["time"] != [day]:
        return FALLBACK
    high, rain = daily["temperature_2m_max"][0], daily["precipitation_probability_max"][0]
    if not math.isfinite(high) or not 0 <= rain <= 100:
        return FALLBACK
    # Forecast responses have no venue URL. Link the exact public, key-free forecast we received.
    return _publish(ctx, "Activities", "Open-Meteo", [{
        "day": day, "high_celsius": high, "max_precipitation_probability_percent": rain,
        "source": FORECAST + "?" + urlencode(params),
    }])


def available_integrations() -> list[str]:
    """Report configuration only. This does not probe provider accounts or reveal keys."""
    names = []
    if _setting("GOOGLE_PLACES_API_KEY"):
        names.append("Google Places API")
    if _catalog_endpoint():
        names.append("Restaurant catalog API")
    if _setting("TICKETMASTER_API_KEY"):
        names.append("Ticketmaster Discovery API")
    return names + ["Open-Meteo weather"]


def live_tools_for(role: str) -> list:
    """Only the relevant specialist can ask for each optional lookup."""
    tools = []
    if role in {"Restaurants", "Activities"} and _setting("GOOGLE_PLACES_API_KEY"):
        tools.append(_places_for(role))
    if role == "Restaurants" and _catalog_endpoint():
        tools.append(restaurant_catalog)
    if role == "Events" and _setting("TICKETMASTER_API_KEY"):
        tools.append(ticketmaster)
    if role == "Activities":
        tools.append(weather)
    return tools
