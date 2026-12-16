"""Test the live workflow offline. The real SDK handles each transfer and search result."""

import asyncio
import json

from agents import Model, ModelResponse, Usage, WebSearchTool
from openai.types.responses import (
    ResponseFunctionToolCall, ResponseFunctionWebSearch, ResponseOutputMessage, ResponseOutputText,
)
import pytest

from planner import run_plan
from planner_tools import trip_input
from profile_model import TravelerProfile
import travel_tools
import workshop


MENU = "https://cafe.example.com/menu"
SHOW = "https://theatre.example.com/shows"
TOUR = "https://museum.example.com/visits"


def message(text):
    # A normal text answer ends an SDK run, even if a specialist still owes a report.
    return ResponseOutputMessage(
        id="msg_test", type="message", role="assistant", status="completed",
        content=[ResponseOutputText(type="output_text", text=text, annotations=[])],
    )


class ResearchModel(Model):
    """Give the runner predictable responses, including real SDK web search objects."""

    def __init__(self):
        # What the search returned and what the agent claims are deliberately separate.
        self.observed = {"Restaurants": [MENU], "Events": [SHOW], "Activities": [TOUR]}
        self.reports = {
            "Restaurants": dict(title="Lunch", day="2027-05-09", time="12:00", price="£18.20",
                                sources=[MENU], caveat="Ask about preparation."),
            "Events": dict(title="Comedy", day="2027-05-08", time="19:00", price="£22.10",
                           sources=[SHOW], caveat="Check seating."),
            "Activities": dict(title="Museum", day="2027-05-07", time="10:00", price="Free",
                               sources=[TOUR], caveat="Check entry hours."),
        }
        self.visits = []
        self.text_first = False
        self.retries = 0
        self.turn = 0

    def transfer(self, name, report):
        # The SDK reads these arguments and runs the handoff's validation callback.
        return ResponseFunctionToolCall(
            type="function_call", call_id=f"call_{self.turn}", name=name, arguments=json.dumps(report),
        )

    async def get_response(self, system_instructions, input, model_settings, tools,
                           output_schema, handoffs, tracing, **kwargs):
        self.turn += 1
        if not handoffs:
            # The browser must show only the checked records, never unchecked model prose.
            output = [message("Unverified claim about a booking.")]
        elif handoffs[0].tool_name != "transfer_to_planner":
            # Planner should see only the specialists who have yet to return a report.
            assert not tools
            target = handoffs[0]
            assert target.agent_name not in self.visits
            self.visits.append(target.agent_name)
            output = [self.transfer(target.tool_name, {})]
        else:
            role = self.visits[-1]
            report = self.transfer("transfer_to_planner", self.reports[role])
            if tools:
                assert any(isinstance(tool, WebSearchTool) for tool in tools)
                assert "web_search_call.action.sources" in model_settings.response_include
                # These source URLs come from the service, before the specialist writes its report.
                search = ResponseFunctionWebSearch(
                    id=f"ws_{self.turn}", type="web_search_call", status="completed",
                    action={"type": "search", "query": role, "sources": [
                        {"type": "url", "url": url} for url in self.observed[role]
                    ]},
                )
                output = [search, message("I found lunch.") if self.text_first and role == "Restaurants" else report]
            else:
                # The follow-up must request just the report without paying for a second search.
                assert model_settings.tool_choice == "transfer_to_planner"
                assert MENU in input[-1]["content"]
                self.retries += 1
                output = [report]
        return ModelResponse(output=output, usage=Usage(), response_id=None)

    def stream_response(self, *args, **kwargs):
        raise AssertionError("The lab waits for a complete reply.")


@pytest.fixture()
def run(monkeypatch):
    # No account setup is needed. Do not even read the machine's provider settings.
    monkeypatch.setattr(travel_tools, "_setting", lambda name: "")
    trip = TravelerProfile(
        area="London", country="United Kingdom", location_confirmed=True,
        start_date="2027-05-07", end_date="2027-05-09", budget="£100",
    )

    def execute(model):
        state = trip_input("Plan a lunch, a show and a museum visit.", trip)
        return asyncio.run(run_plan(state, model, mode="live"))

    return execute


def test_two_specialists_finish_even_after_a_written_answer(monkeypatch, run):
    # The guided lab works before the learner adds the third specialist.
    def pair(model):
        return workshop.connect_team(workshop.make_planner(model),
                                     [workshop.make_restaurants(model), workshop.make_events(model)])

    monkeypatch.setattr(workshop, "build_team", pair)
    model = ResearchModel()
    model.text_first = True
    plan = run(model)
    assert model.retries == 1
    assert plan["route"] == ["Planner", "Restaurants", "Planner", "Events", "Planner"]
    assert [s["source"] for s in plan["stops"]] == [SHOW, MENU]
    assert plan["total_gbp"] == 40.30 and plan["gaps"] == []


def test_three_specialists_return_checked_stops_in_trip_order(run):
    model = ResearchModel()
    # Duplicate links and citations borrowed from Restaurants must disappear from Events.
    model.reports["Events"]["sources"] = [MENU, SHOW, SHOW]
    plan = run(model)
    assert plan["mode"] == "live"
    assert plan["route"] == ["Planner", "Restaurants", "Planner", "Events", "Planner", "Activities", "Planner"]
    assert [s["sources"] for s in plan["stops"]] == [[TOUR], [SHOW], [MENU]]
    assert [s["price"] for s in plan["stops"]] == ["Free", "£22.10", "£18.20"]
    assert plan["total_gbp"] == 40.30 and not plan["gaps"]
    assert "Museum, Comedy, Lunch" in plan["answer"] and "booking" not in plan["answer"]


@pytest.mark.parametrize("price, label", [("", "Price unconfirmed"), ("€15", "€15"), ("£10–£20", "£10–£20")])
def test_uncertain_or_non_pound_prices_keep_their_label_without_a_total(run, price, label):
    model = ResearchModel()
    model.reports["Events"]["price"] = price
    plan = run(model)
    assert plan["stops"][1]["price"] == label
    assert plan["total_gbp"] is None and not plan["gaps"]


@pytest.mark.parametrize("observed, claimed", [
    ([SHOW], MENU),  # Another specialist found this URL.
    ([SHOW], "https://unseen.example.com/offer"),  # The model made up a source.
    (["http://theatre.example.com/shows"], "http://theatre.example.com/shows"),
    (["https://api.open-meteo.com/v1/forecast"], "https://api.open-meteo.com/v1/forecast"),
])
def test_unverified_listing_leaves_a_gap_instead_of_a_partial_total(run, observed, claimed):
    model = ResearchModel()
    model.observed["Events"] = observed
    model.reports["Events"]["sources"] = [claimed]
    plan = run(model)
    assert [gap["specialist"] for gap in plan["gaps"]] == ["Events"]
    assert [s["title"] for s in plan["stops"]] == ["Museum", "Lunch"]
    assert "Comedy" not in plan["answer"] and plan["total_gbp"] is None


def test_wrong_dates_leave_a_gap_even_with_valid_sources(run):
    model = ResearchModel()
    for report in model.reports.values():
        report["day"] = "2027-06-08"
    plan = run(model)
    assert len(plan["gaps"]) == 3 and not plan["stops"]
    assert plan["answer"] == "No sourced stops found." and plan["total_gbp"] is None
