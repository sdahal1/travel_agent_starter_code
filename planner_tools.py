"""Three local tools. All listings and source addresses are fictional."""

import json
from dataclasses import dataclass, field
from datetime import timedelta

from agents import RunContextWrapper, function_tool

from profile_model import TravelerProfile, UnknownDestination


@dataclass
class State:
    # Each request gets its own trip and an empty list. No other user shares it.
    trip: TravelerProfile
    prompt: str
    findings: list[dict] = field(default_factory=list)
    # Live sources belong to one specialist on one trip. Never reuse another trip's URLs.
    sources: dict[str, set[str]] = field(default_factory=dict)
    gaps: list[dict] = field(default_factory=list)


def make_state(question: str, trip: TravelerProfile) -> State:
    # Only offline practice is limited to our two sample cities.
    if trip.country.casefold() not in {"united kingdom", "uk", "gb", "england"} or (
        trip.area.casefold() not in {"york", "london"}
    ):
        raise UnknownDestination("The fictional catalog covers York and London in the United Kingdom. Try either city.")
    return trip_input(question, trip)


def trip_input(question: str, trip: TravelerProfile) -> State:
    # Live research and Lesson 1 can start with any confirmed destination.
    # The model gets JSON text. The tools get the original checked dates in state.trip.
    prompt = json.dumps(
        {"question": question, "profile": trip.model_dump(mode="json")},
        ensure_ascii=False,
    )
    return State(trip=trip, prompt=prompt)


def record(state: State, specialist: str, day, time: str, listing: tuple, caveat: str) -> str:
    # A repeated lookup must not add the same stop or charge twice.
    for finding in state.findings:
        if finding["specialist"] == specialist:
            return json.dumps(finding, ensure_ascii=False)

    title, cost, source = listing
    finding = {
        "specialist": specialist, "title": title,
        "day": day.isoformat(), "time": time, "cost_gbp": cost,
        "source": source, "caveat": caveat,
    }
    # The app uses this record for display. The SDK returns the same facts to the model.
    state.findings.append(finding)
    return json.dumps(finding, ensure_ascii=False)


@function_tool
def restaurant_menu(ctx: RunContextWrapper[State]) -> str:
    """Find a fictional lunch on the last day and flag preparation questions."""
    # The SDK supplies ctx. The model cannot change the confirmed destination.
    trip = ctx.context.trip
    menus = {
        "london": ("Canal Café", 18, "https://cafe.example/menu"),
        "york": ("Garden Café", 14, "https://garden.example/menu"),
    }
    return record(ctx.context, "Restaurants", trip.end_date, "12:00",
                  menus[trip.area.casefold()], "Ask about shared preparation.")


@function_tool
def event_listings(ctx: RunContextWrapper[State]) -> str:
    """Look up a fictional comedy show during the trip and its ticket price."""
    trip = ctx.context.trip
    shows = {
        "london": ("River Comedy", 22, "https://venue.example/show"),
        "york": ("York Comedy Club", 16, "https://comedy.example/show"),
    }
    # Use the second night if available, or the first night for a day trip.
    day = trip.start_date
    if day < trip.end_date:
        day += timedelta(days=1)
    return record(ctx.context, "Events", day, "19:00",
                  shows[trip.area.casefold()], "Check accessible seating and tickets.")


@function_tool
def activity_hours(ctx: RunContextWrapper[State]) -> str:
    """Find a fictional free museum on the first morning and its accessible entrance."""
    trip = ctx.context.trip
    museums = {
        "london": ("Print Museum", 0, "https://museum.example/hours"),
        "york": ("Riverside Museum", 0, "https://riverside.example/hours"),
    }
    # Zero is a real price for a free visit, so keep it in the record.
    return record(ctx.context, "Activities", trip.start_date, "10:00",
                  museums[trip.area.casefold()], "Use the east lift for step-free entry.")
