"""Eight short exercises. Run each checkpoint before moving to the next."""

# Agent describes a job. Runner does the work. RunConfig sets options for the run.
from agents import Agent, Runner, RunConfig

# Each of these Python tools reads one part of our fictional catalog.
from planner_tools import restaurant_menu, event_listings, activity_hours


def make_planner(model):
    # TODO 1. Describe the Planner's job. Keep the supplied model.
    raise NotImplementedError("Lesson 1: make_planner")


def make_restaurants(model):
    # TODO 2. Give the Restaurants agent a menu lookup and a route home in words.
    raise NotImplementedError("Lesson 2: make_restaurants")


def make_events(model):
    # TODO 3. Give the Events agent its own job and dated listings tool.
    raise NotImplementedError("Lesson 3: make_events")


def connect_team(planner, specialists):
    # TODO 4. Link the planner to each specialist and each one back to the planner.
    raise NotImplementedError("Lesson 4: connect_team")


async def run_team(planner, state):
    # TODO 5. Wait for the SDK to finish the trip and return its result.
    raise NotImplementedError("Lesson 5: run_team")


def organize_trip(state):
    # TODO 6. Sort the findings by day and time, then add their prices.
    raise NotImplementedError("Lesson 6: organize_trip")


def make_activities(model):
    # TODO 7. Use the first two agents as examples to build an Activities specialist.
    raise NotImplementedError("Lesson 7: make_activities")


def build_team(model):
    # This version already runs with two specialists after Lesson 6.
    planner = make_planner(model)
    specialists = [
        make_restaurants(model),
        make_events(model),
        # TODO 8. Add your third specialist here.
    ]
    # connect_team gives each specialist a way to hand control back.
    return connect_team(planner, specialists)
