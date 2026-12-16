"""Eight checkpoints. Each uses the learner's own code without a live model."""

import asyncio

from agents import Agent, HandoffOutputItem, ToolCallItem

import workshop
from planner import practice_answer
from planner_tools import activity_hours, event_listings, make_state, restaurant_menu
from practice_model import PracticeModel
from profile_model import TravelerProfile


def london_trip():
    # Reuse the same three days so we can compare the lesson results.
    return TravelerProfile(
        area="London", country="United Kingdom", location_confirmed=True,
        start_date="2027-05-07", end_date="2027-05-09", budget="£100",
        dietary_needs=["Gluten-free"], interests=["Comedy", "Museums"],
        mobility_preference="Step-free access",
    )


def check_agent(agent, name, model, tools):
    # Keep each agent's instructions and tool permissions separate.
    assert isinstance(agent, Agent), "Return the Agent you created."
    assert agent.name == name, f"Use the name {name} for this role."
    assert agent.model is model, "Keep the supplied model so the offline run works."
    assert agent.instructions and agent.instructions.strip(), "Describe the agent's job."
    assert agent.tools == tools, f"Check which tools belong to {name}."


def test_step_01_planner():
    model = PracticeModel()
    # A planner delegates. Its team will be connected later.
    check_agent(workshop.make_planner(model), "Planner", model, [])


def test_step_02_restaurants():
    model = PracticeModel()
    # A menu lookup belongs with Restaurants.
    check_agent(workshop.make_restaurants(model), "Restaurants", model, [restaurant_menu])


def test_step_03_events():
    model = PracticeModel()
    # Events needs its own dated ticket listing.
    check_agent(workshop.make_events(model), "Events", model, [event_listings])


def test_step_04_handoffs():
    model = PracticeModel()
    planner = workshop.make_planner(model)
    specialists = [workshop.make_restaurants(model), workshop.make_events(model)]
    # Check both directions using the actual agent objects.
    assert workshop.connect_team(planner, specialists) is planner
    assert planner.handoffs == specialists, "Connect both specialists to Planner."
    for agent in specialists:
        assert len(agent.handoffs) == 1 and agent.handoffs[0] is planner, (
            f"{agent.name} needs a route back to the original Planner."
        )


def test_step_05_run_team():
    # The SDK should transfer control, execute each lookup and return to Planner.
    model = PracticeModel()
    planner = workshop.connect_team(
        workshop.make_planner(model),
        [workshop.make_restaurants(model), workshop.make_events(model)],
    )
    state = make_state("Find a lunch and a show.", london_trip())
    # Stop here if an edit accidentally picked an online model.
    assert all(agent.model is model for agent in [planner, *planner.handoffs])
    result = asyncio.run(workshop.run_team(planner, state))
    assert result.last_agent is planner and result.final_output
    assert [item.target_agent.name for item in result.new_items if isinstance(item, HandoffOutputItem)] == [
        "Restaurants", "Planner", "Events", "Planner",
    ]
    assert [item.raw_item.name for item in result.new_items if isinstance(item, ToolCallItem)] == [
        "restaurant_menu", "event_listings",
    ]
    assert len(state.findings) == 2, "Pass state as the runner's context."


def test_step_06_organize_trip():
    state = make_state("Put these visits in order.", london_trip())
    # Two visits share a date, so the time breaks the tie. One visit is free.
    lunch = {"day": "2027-05-09", "time": "12:00", "cost_gbp": 18}
    show = {"day": "2027-05-08", "time": "19:00", "cost_gbp": 22}
    tour = {"day": "2027-05-08", "time": "10:00", "cost_gbp": 0}
    state.findings = [lunch, show, tour]
    plan = workshop.organize_trip(state)
    assert plan["stops"] == [tour, show, lunch], "Sort by day, then by time."
    assert plan["total_gbp"] == 40, "Add each listed price once, including zero."


def test_step_07_activities():
    model = PracticeModel()
    # This tests the new specialist before it joins the team.
    check_agent(workshop.make_activities(model), "Activities", model, [activity_hours])


def test_step_08_completed_team():
    # Exercise the same path as the practice server. No API key is required.
    plan = practice_answer("Plan lunch, comedy and a museum.", london_trip())
    assert plan["route"] == [
        "Planner", "Restaurants", "Planner", "Events", "Planner", "Activities", "Planner",
    ], "Connect all three specialists and return to Planner after each visit."
    assert [s["specialist"] for s in plan["stops"]] == ["Activities", "Events", "Restaurants"]
    assert [s["title"] for s in plan["stops"]] == ["Print Museum", "River Comedy", "Canal Café"]
    assert plan["total_gbp"] == 40
    assert all(s["source"] and s["caveat"] for s in plan["stops"])
