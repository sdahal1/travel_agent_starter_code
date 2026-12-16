"""Connect the local web form to the team's SDK run."""

import asyncio
import os

from agents import HandoffOutputItem, OpenAIResponsesModel
from openai import AsyncOpenAI

from planner_tools import make_state, trip_input
from practice_model import PracticeModel
import workshop


def inspect_planner(question, trip):
    # Create the learner's planner without calling a model or any specialist.
    planner = workshop.make_planner(PracticeModel())
    state = trip_input(question, trip)
    return {
        "mode": "inspect", "planner": planner.name,
        "instructions": planner.instructions, "input": state.prompt,
        "answer": "Planner created. Compare its instructions with the submitted trip. No model ran.",
    }


async def run_plan(state, model, mode):
    # The learner defines the team and starts the SDK runner in workshop.py.
    planner = workshop.build_team(model)
    if mode == "live":
        # Keep the team you built. Replace the sample lookups before the first turn.
        from live_research import configure_live_team, run_research
        configure_live_team(planner, state)
        return await run_research(planner, state, workshop.run_team, workshop.organize_trip)
    # Omitting model= in a learner's Agent would select an online default.
    # Check every connected agent before the first turn can start.
    if mode == "practice":
        for agent in [planner, *planner.handoffs]:
            if agent.model is not model:
                raise RuntimeError(f"{agent.name} must keep the supplied practice model.")
    result = await workshop.run_team(planner, state)

    # Build the diagram from actual SDK transfers. A tool call is not a handoff.
    route = [planner.name]
    for item in result.new_items:
        if isinstance(item, HandoffOutputItem):
            route.append(item.target_agent.name)

    # Only a complete round trip is ready to display. Check the data and who ended the run.
    expected = {agent.name for agent in planner.handoffs}
    visited = {item["specialist"] for item in state.findings}
    if not expected or expected != visited:
        raise RuntimeError("Each specialist must record a finding.")
    if result.last_agent is not planner or not isinstance(result.final_output, str) or not result.final_output.strip():
        raise RuntimeError("The planner needs to return the final answer.")

    # In a round trip, every other entry is Planner. Each specialist appears once.
    if (route[::2] != [planner.name] * (len(expected) + 1)
            or sorted(route[1::2]) != sorted(expected)):
        raise RuntimeError("The team did not finish one round trip per specialist.")

    # In practice mode, all the prices and sources come from the offline tools.
    plan = workshop.organize_trip(state)
    return {
        "mode": mode, "route": route, "answer": result.final_output,
        "stops": plan["stops"],
        "total_gbp": plan["total_gbp"],
    }


def plan_trip(question, trip, model, mode="practice"):
    # The local web server is synchronous. Run the SDK's async work to completion.
    state = make_state(question, trip)
    return asyncio.run(run_plan(state, model, mode))


def practice_answer(question, trip):
    # This model chooses the next action locally. No key or network call is needed.
    return plan_trip(question, trip, PracticeModel())


def live_answer(question, trip):
    # Send the supplied trip to the live team without consulting the practice catalog.
    state = trip_input(question, trip)

    async def request():
        # Each HTTP request has its own event loop. Close its client before that loop ends.
        async with AsyncOpenAI(max_retries=0, timeout=90) as client:
            model = OpenAIResponsesModel(os.environ["OPENAI_MODEL"], client)
            return await run_plan(state, model, "live")

    return asyncio.run(request())
