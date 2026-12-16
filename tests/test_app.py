"""Check the supplied form and fictional catalog without calling OpenAI."""

import asyncio
import json

from agents import RunContextWrapper

from planner import practice_answer
from planner_tools import activity_hours, event_listings, make_state, restaurant_menu
from profile_model import TravelerProfile
from web import answer_request, fixture_answer


def form():
    # A day trip tests that every suggested stop stays inside the selected dates.
    return {
        "question": "Find lunch and a show.",
        "profile": {
            "area": "York", "country": "UK", "location_confirmed": True,
            "start_date": "2027-05-10", "end_date": "2027-05-10", "budget": "£100",
        },
    }


def test_starter_returns_the_same_answer_for_different_trips():
    # This is what the instructor demonstrates before connecting the agents.
    first = form()
    second = form()
    second["profile"]["area"] = "London"
    second["question"] = "What museum can I visit?"
    assert answer_request(first) == answer_request(second) == (200, fixture_answer())


def test_invalid_trips_never_reach_the_planner():
    def unexpected(*args):
        raise AssertionError("The planner should not run for an invalid trip.")

    for update in [{"location_confirmed": False}, {"end_date": "2027-05-09"}, {"budget": " "}]:
        request = form()
        request["profile"].update(update)
        assert answer_request(request, unexpected)[0] == 400
    assert answer_request(form() | {"question": ""}, unexpected)[0] == 400


def test_unsupported_city_has_no_invented_stops():
    # Refuse to substitute a listing for the wrong city or country.
    for update in [{"area": "Paris"}, {"country": "Canada"}]:
        request = form()
        request["profile"].update(update)
        status, reply = answer_request(request, practice_answer)
        assert status == 400 and "York and London" in reply["error"]


def test_tools_use_the_validated_trip_and_record_each_stop_once():
    request = form()
    trip = TravelerProfile.model_validate(request["profile"])
    state = make_state(request["question"], trip)
    assert json.loads(state.prompt) == request | {"profile": trip.model_dump(mode="json")}
    context = RunContextWrapper(context=state)
    # Request the menu twice. A repeat lookup should never double the total.
    for tool in [restaurant_menu, event_listings, activity_hours, restaurant_menu]:
        reply = asyncio.run(tool.on_invoke_tool(context, "{}"))
        assert json.loads(reply) in state.findings
    assert [s["title"] for s in state.findings] == ["Garden Café", "York Comedy Club", "Riverside Museum"]
    assert all(s["day"] == "2027-05-10" for s in state.findings)
    assert sum(s["cost_gbp"] for s in state.findings) == 30
    # Starting another trip creates a fresh list.
    assert make_state("Another trip?", trip).findings == []


def test_inspect_creates_only_the_planner_for_every_valid_trip(monkeypatch):
    from planner import inspect_planner
    import workshop

    # Starting the team would require later lessons. This preview must never do that.
    def unexpected_run(*args):
        raise AssertionError("Inspection should stop after creating the planner.")

    monkeypatch.setattr(workshop, "build_team", unexpected_run)
    monkeypatch.setattr(workshop, "run_team", unexpected_run)
    for city, country in [("Paris", "France"), ("Rome", "Italy")]:
        payload = form()
        payload["profile"].update(area=city, country=country)
        payload["question"] = f"What can I visit in {city}?"
        status, result = answer_request(payload, inspect_planner)
        assert status == 200 and result["mode"] == "inspect" and result["planner"] == "Planner"
        assert result["instructions"] and "stops" not in result
        submitted = json.loads(result["input"])
        assert submitted["question"] == payload["question"]
        assert submitted["profile"]["area"] == city
    payload["profile"]["location_confirmed"] = False
    assert answer_request(payload, inspect_planner)[0] == 400
