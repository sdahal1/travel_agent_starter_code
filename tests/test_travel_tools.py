"""Exercise the real SDK tools with invented provider replies. No credentials or network needed."""

import asyncio
from collections import deque
from datetime import datetime, timedelta, timezone
import json
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

from agents import RunContextWrapper
import pytest

from planner_tools import State
from profile_model import TravelerProfile
import travel_tools as tools


@pytest.fixture()
def lab(monkeypatch):
    # Only these invented values exist from a tool's point of view.
    settings = {
        "GOOGLE_PLACES_API_KEY": "mock-places",
        "RESTAURANT_CATALOG_URL": "https://catalog.example.com/menu",
        "RESTAURANT_CATALOG_API_KEY": "mock-catalog",
        "TICKETMASTER_API_KEY": "mock-ticket",
    }
    monkeypatch.setattr(tools, "_setting", lambda name: settings.get(name, ""))
    calls, replies = [], deque()

    class FakeConnection:
        # Replace HTTPS itself, so even a failing test cannot contact a provider.
        def __init__(self, host, timeout):
            self.host, self.timeout = host, timeout

        def set_debuglevel(self, level):
            self.debug = level

        def request(self, method, path, body, headers):
            self.method, self.path, self.headers = method, path, headers
            self.params = {k: v[0] for k, v in parse_qs(urlsplit(path).query).items()}
            self.body = json.loads(body) if body else None
            calls.append(self)

        def getresponse(self):
            reply = replies.popleft()
            if isinstance(reply, Exception):
                raise reply
            if isinstance(reply, int):
                return SimpleNamespace(status=reply)
            raw = reply if isinstance(reply, bytes) else json.dumps(reply).encode()
            return SimpleNamespace(status=200, read=lambda limit: raw[:limit])

        def close(self):
            self.closed = True

    monkeypatch.setattr(tools, "HTTPSConnection", FakeConnection)
    today = datetime.now(timezone.utc).date()
    trip = TravelerProfile(area="London", country="United Kingdom", location_confirmed=True,
                           start_date=today, end_date=today + timedelta(days=4), budget="£100")
    ctx = RunContextWrapper(context=State(trip=trip, prompt="Plan a visit."))

    def invoke(role, name, **args):
        # Use the same SDK entry point a real model's tool call would reach.
        tool = next(t for t in tools.live_tools_for(role) if t.name == name)
        return asyncio.run(tool.on_invoke_tool(ctx, json.dumps(args)))

    return SimpleNamespace(settings=settings, calls=calls, replies=replies, invoke=invoke,
                           day=today.isoformat(), trip=trip, sources=ctx.context.sources)


def test_only_configured_tools_appear_on_each_specialist(lab):
    def names(role):
        return [t.name for t in tools.live_tools_for(role)]

    assert names("Restaurants") == ["google_places", "restaurant_catalog"]
    assert names("Events") == ["ticketmaster"]
    assert names("Activities") == ["google_places", "weather"]
    assert names("Planner") == []
    assert tools.available_integrations() == [
        "Google Places API", "Restaurant catalog API", "Ticketmaster Discovery API", "Open-Meteo weather",
    ]
    lab.settings.clear()
    assert names("Restaurants") == names("Events") == []
    assert names("Activities") == ["weather"]
    assert tools.available_integrations() == ["Open-Meteo weather"]
    assert not lab.calls


@pytest.mark.parametrize("role", ["Restaurants", "Activities"])
def test_places_checks_country_city_and_maps_link_before_saving(lab, role):
    def place(city, code, url):
        return {"displayName": {"text": "Town Hall"}, "formattedAddress": "High Street",
                "addressComponents": [{"types": ["postal_town"], "longText": city},
                                      {"types": ["country"], "shortText": code}],
                "googleMapsUri": url, "extra": "undisclosed field"}

    source = "https://maps.google.com/?cid=123"
    lab.replies.append({"places": [place("London", "CA", "https://maps.google.com/?cid=101"),
                                   place("York", "GB", "https://maps.google.com/?cid=102"),
                                   place("London", "GB", "https://www.google.com/url?q=bad"),
                                   place("London", "GB", source)]})
    reply = lab.invoke(role, "google_places", query="Town Hall")
    assert "mock-places" not in reply and "undisclosed field" not in reply
    assert json.loads(reply)["results"] == [{"venue": "Town Hall", "address": "High Street", "source": source}]
    assert lab.sources == {role: {source}}
    call, = lab.calls
    assert (call.host, call.method, call.path) == ("places.googleapis.com", "POST", "/v1/places:searchText")
    assert call.headers["X-Goog-Api-Key"] == "mock-places"
    assert "*" not in call.headers["X-Goog-FieldMask"]
    assert call.body["textQuery"] == "Town Hall in London, United Kingdom"
    assert call.body.get("includedType") == ("restaurant" if role == "Restaurants" else None)


def test_catalog_uses_trusted_endpoint_and_checks_returned_trip(lab):
    params = {"city": "London", "country": "United Kingdom", "venue": "Lunch & Tea", "day": lab.day}
    record = dict(params, menu="Soup", availability="Lunch only", source="https://cafe.example.com/menu")
    lab.replies.extend([dict(record, day="1999-01-01"), record, record])
    lookup = lambda: lab.invoke("Restaurants", "restaurant_catalog", venue=params["venue"], day=lab.day)
    assert lookup() == tools.FALLBACK and not lab.sources
    assert json.loads(lookup())["results"][0]["menu"] == "Soup"
    assert lab.sources == {"Restaurants": {record["source"]}}
    call = lab.calls[0]
    assert (call.host, call.method, call.params) == ("catalog.example.com", "GET", params)
    assert call.headers["Authorization"] == "Bearer mock-catalog"
    del lab.settings["RESTAURANT_CATALOG_API_KEY"]
    assert "Soup" in lookup() and "Authorization" not in lab.calls[-1].headers


@pytest.mark.parametrize("url", ["http://catalog.example.com", "https://localhost/", "https://127.0.0.1/",
                                 "https://user@catalog.example.com", "https://catalog.example.com/?token=bad"])
def test_untrusted_catalog_settings_disable_the_integration(lab, url):
    lab.settings["RESTAURANT_CATALOG_URL"] = url
    assert "Restaurant catalog API" not in tools.available_integrations()
    assert "restaurant_catalog" not in {t.name for t in tools.live_tools_for("Restaurants")}
    assert not lab.calls


def test_ticketmaster_filters_for_local_date_location_and_status(lab):
    source = "https://www.ticketmaster.co.uk/event/123"

    def show(day, city, status):
        return {"name": "Comedy", "url": source,
                "dates": {"start": {"localDate": day, "localTime": "19:00:00"}, "status": {"code": status}},
                "_embedded": {"venues": [{"city": {"name": city}, "name": "Hall", "country": {"countryCode": "GB"}}]},
                "priceRanges": [{"currency": "GBP", "min": 20, "max": 40}]}

    lab.replies.append({"_embedded": {"events": [
        show("1999-01-01", "London", "onsale"), show(lab.day, "York", "onsale"),
        show(lab.day, "London", "cancelled"), show(lab.day, "London", "onsale"),
    ]}})
    reply = lab.invoke("Events", "ticketmaster", keyword="Comedy", day=lab.day)
    row, = json.loads(reply)["results"]
    assert "mock-ticket" not in reply and row["listed_price"] == {"currency": "GBP", "min": 20, "max": 40}
    assert row["time"] == "19:00:00" and lab.sources == {"Events": {source}}
    call, = lab.calls
    assert call.host == "app.ticketmaster.com" and call.method == "GET"
    assert call.params["countryCode"] == "GB" and call.params["city"] == "London"
    assert call.params["localStartDateTime"] == f"{lab.day}T00:00:00,{lab.day}T23:59:59"
    assert call.params["apikey"] == "mock-ticket"


def test_invalid_dates_do_not_get_sent_to_providers(lab):
    for role, name, args in [("Restaurants", "restaurant_catalog", {"venue": "Café"}),
                             ("Events", "ticketmaster", {"keyword": "Jazz"}), ("Activities", "weather", {})]:
        assert lab.invoke(role, name, day="1999-01-01", **args) == tools.FALLBACK
    assert not lab.calls and not lab.sources


def test_weather_uses_exact_destination_and_dates_or_asks_for_clarification(lab):
    city = {"name": "London", "country_code": "GB", "feature_code": "PPLC", "latitude": 51.5, "longitude": -0.125}
    forecast = {"daily": {"time": [lab.day], "temperature_2m_max": [18], "precipitation_probability_max": [20]}}
    lab.replies.extend([{"results": [city, dict(city, latitude=51)]},
                        {"results": [dict(city, country_code="CA"), city]}, forecast])
    assert "more precise" in lab.invoke("Activities", "weather", day=lab.day)
    assert len(lab.calls) == 1 and not lab.sources
    result, = json.loads(lab.invoke("Activities", "weather", day=lab.day))["results"]
    assert result["high_celsius"] == 18 and result["max_precipitation_probability_percent"] == 20
    geo, call = lab.calls[1:]
    assert geo.host == "geocoding-api.open-meteo.com" and geo.params["countryCode"] == "GB"
    assert call.host == "api.open-meteo.com" and call.params["start_date"] == call.params["end_date"] == lab.day
    assert lab.sources == {"Activities": {"https://" + call.host + call.path}}
    lab.trip.end_date += timedelta(days=40)
    assert "unavailable" in lab.invoke("Activities", "weather", day=lab.trip.end_date.isoformat())
    assert len(lab.calls) == 3


def test_provider_errors_redirects_and_oversized_replies_fall_back_privately(lab, caplog):
    for reply in [OSError("private request?apikey=mock-ticket"), 302, 429, 503, b"?", b"x" * (tools.MAX_BYTES + 1)]:
        lab.replies.append(reply)
        response = lab.invoke("Events", "ticketmaster", day=lab.day, keyword="Comedy")
        assert response == tools.FALLBACK
    assert len(lab.calls) == 6 and all(c.closed and c.debug == 0 and 0 < c.timeout <= 6 for c in lab.calls)
    assert "mock-ticket" not in caplog.text and not lab.sources


def test_catalog_never_returns_credentials_or_private_links(lab):
    for menu, url in [("mock-catalog", "https://cafe.example.com/menu"),
                      ("Soup", "https://cafe.example.com/menu?access_token=hidden"),
                      ("Soup", "https://cafe.example.com/menu?info=mock%2Dcatalog"),
                      ("Soup", "http://cafe.example.com/menu")]:
        lab.replies.append({"city": "London", "country": "United Kingdom", "venue": "Lunch", "day": lab.day,
                            "menu": menu, "availability": "Open", "source": url})
        assert lab.invoke("Restaurants", "restaurant_catalog", venue="Lunch", day=lab.day) == tools.FALLBACK
    assert not lab.sources
