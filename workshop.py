"""The eight functions you build in the Fieldwork travel lab."""
from agents import Agent, Runner, RunConfig, WebSearchTool

def make_researcher(model):
    """TODO: Give the researcher a name, instructions, and the supplied model."""
    raise NotImplementedError('Lesson 1: make_researcher')

async def run_turn(agent, messages):
    """TODO: Run the agent on the supplied messages and return its result."""
    raise NotImplementedError('Lesson 2: run_turn')

def profile_message(profile):
    """TODO: Turn the validated traveler profile into a user message."""
    raise NotImplementedError('Lesson 3: profile_message')

def enable_search(agent):
    """TODO: Return a copy of the agent with hosted web search enabled."""
    raise NotImplementedError('Lesson 4: enable_search')

def apply_food_policy(agent):
    """TODO: Extend the instructions to distinguish menu claims from preparation evidence."""
    raise NotImplementedError('Lesson 5: apply_food_policy')

def date_the_research(agent, today):
    """TODO: Add the research date and guidance about holiday closures."""
    raise NotImplementedError('Lesson 6: date_the_research')

def format_answer(result, sources):
    """TODO: Display cited text with its sources or report missing evidence."""
    raise NotImplementedError('Lesson 7: format_answer')

def remember_answer(messages, answer):
    """TODO: Add the exact displayed reply to the message history."""
    raise NotImplementedError('Lesson 8: remember_answer')
