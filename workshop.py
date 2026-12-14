"""The eight functions you build in the Fieldwork travel lab."""
from agents import Agent, Runner, RunConfig, WebSearchTool


def make_researcher(model):
    # An agent holds the job description and the configured model.
    return Agent(
        name="Travel researcher",
        instructions="Find dated venue evidence. Cite sources and report gaps.",
        model=model,
    )


async def run_turn(agent, messages):
    # The runner sends the conversation and waits for the model's result.
    return await Runner.run(
        agent, messages, max_turns=1,
        run_config=RunConfig(tracing_disabled=True),
    )


def profile_message(profile):
    # Serialize the validated trip so the model can read the traveler's preferences.
    return {"role": "user", "content": profile.model_dump_json()}


def enable_search(agent):
    # The hosted tool lets the model request evidence during its turn.
    return agent.clone(tools=[WebSearchTool()])


def apply_food_policy(agent):
    # Preserve the original job and add a rule for questions about food.
    return agent.clone(
        instructions=agent.instructions + (
            " Separate menu claims from preparation evidence."
            " Ask the venue about unknown preparation practices."
        ),
    )


def date_the_research(agent, today):
    # Give 'today' a precise meaning and distinguish it from the visit date.
    return agent.clone(
        instructions=agent.instructions + (
            f" Today is {today.isoformat()}. Check actual visit dates,"
            " holiday closures and conflicts on official venue pages."
        ),
    )


def format_answer(result, sources):
    # An uncited answer stays out of both the display and the conversation.
    if not sources or not result.final_output:
        return "I could not verify an answer from a cited web source."
    links = [f"- {title} — {url}" for url, title in sources.items()]
    return str(result.final_output) + "\n\nSources\n" + "\n".join(links)


def remember_answer(messages, answer):
    # Save exactly the reply the traveler saw for their next question.
    messages.append({"role": "assistant", "content": answer})
