"""Watch a real Agents SDK runner execute a tool using a scripted offline model."""

import argparse
import asyncio
import json
from datetime import date

from agents import Agent, RunConfig, Runner, ToolCallItem, ToolCallOutputItem, function_tool

from travel_lab.scripted_travel_model import FOLLOW_UP, ScriptedTourModel
from travel_lab.tools import event_fits


TRIP = "My trip to York runs from 2027-05-10 to 2027-05-12."


@function_tool
def check_tour_date(event_date: date, start: date, end: date) -> bool:
    """Check whether a tour date falls inside the trip, including its first and last days."""
    return event_fits(event_date, start, end)


async def show_run(agent, messages):
    """Print the input and inspect the items produced by this run."""
    print("Runner input")
    print(json.dumps(messages, indent=2))
    result = await Runner.run(
        agent, messages, max_turns=2, run_config=RunConfig(tracing_disabled=True)
    )
    for item in result.new_items:
        if isinstance(item, ToolCallItem):
            print("Tool request:", item.raw_item.name, item.raw_item.arguments)
        elif isinstance(item, ToolCallOutputItem):
            print("Tool returned:", item.output)
    print("Scripted model steps:", len(result.raw_responses))
    print("Final answer:", result.final_output)
    return result.final_output


async def demonstrate(tour_date, compare_history):
    print("Fictional York museum tour. Model replies are scripted. The SDK and Python tool run locally.")
    agent = Agent(
        name="Tour date checker",
        instructions="Check whether a proposed tour date falls inside the traveler's trip.",
        model=ScriptedTourModel(),
        tools=[check_tour_date],
    )
    profile = {"role": "user", "content": TRIP}
    question = {"role": "user", "content": f"Would a museum tour on {tour_date} fit my trip?"}
    history = [profile, question]
    answer = await show_run(agent, history)
    if compare_history:
        follow_up = {"role": "user", "content": FOLLOW_UP}
        print("\nFollow-up with only the new question")
        await show_run(agent, [follow_up])

        print("\nSame follow-up with the trip, first question and displayed reply")
        history.append({"role": "assistant", "content": answer})
        history.append(follow_up)
        await show_run(agent, history)

        print("\nAnother traveler has the same trip dates and an undated tour")
        history = [profile, {"role": "user", "content": "Would the museum tour fit my trip?"}]
        uncertain_answer = await show_run(agent, history)
        print("\nSame follow-up after the uncertain reply")
        history.append({"role": "assistant", "content": uncertain_answer})
        history.append(follow_up)
        await show_run(agent, history)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tour-date", type=date.fromisoformat, default=date(2027, 5, 12),
                        metavar="YYYY-MM-DD", help="Date to compare against the May 10–12 trip")
    parser.add_argument("--history", action="store_true", help="Compare inputs for a follow-up question")
    args = parser.parse_args()
    asyncio.run(demonstrate(args.tour_date, args.history))


if __name__ == "__main__":
    main()
