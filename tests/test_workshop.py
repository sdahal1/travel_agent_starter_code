"""Each checkpoint can run independently, offline, before later lessons are finished."""
import asyncio
import json
from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock

from agents import Agent, WebSearchTool
from travel_lab.profile_model import TravelerProfile
import workshop


def test_step_01_agent_definition():
    agent = workshop.make_researcher("offline-model")
    assert isinstance(agent, Agent) and agent.model == "offline-model"
    assert agent.name and "cite" in agent.instructions.lower()


def test_step_02_runner(monkeypatch):
    run = AsyncMock(return_value="finished")
    monkeypatch.setattr(workshop.Runner, "run", run)
    assert asyncio.run(workshop.run_turn("agent", "question")) == "finished"
    run.assert_awaited_once()
    args, kwargs = run.await_args
    assert args == ("agent", "question")
    assert kwargs["max_turns"] == 1 and kwargs["run_config"].tracing_disabled


def test_step_03_profile_input():
    profile = TravelerProfile(area="York", country="UK", location_confirmed=True,
                              start_date="2027-05-10", end_date="2027-05-12",
                              budget="moderate", mobility_preference="step-free")
    message = workshop.profile_message(profile)
    assert message["role"] == "user"
    assert json.loads(message["content"]) == profile.model_dump(mode="json")


def test_step_04_hosted_tool():
    researcher = Agent(name="Guide", instructions="Cite evidence.")
    enabled = workshop.enable_search(researcher)
    assert len(enabled.tools) == 1 and isinstance(enabled.tools[0], WebSearchTool)
    assert not researcher.tools and enabled.instructions == researcher.instructions


def test_step_05_food_instructions():
    original = Agent(name="Guide", instructions="Cite evidence.")
    policy = workshop.apply_food_policy(original).instructions.lower()
    assert all(term in policy for term in ("cite evidence", "menu", "preparation", "venue"))


def test_step_06_trip_timing():
    agent = Agent(name="Guide", instructions="Cite evidence.")
    policy = workshop.date_the_research(agent, date(2027, 5, 10)).instructions.lower()
    assert all(term in policy for term in ("cite evidence", "2027-05-10", "visit", "holiday"))


def test_step_07_cited_output():
    result = SimpleNamespace(final_output="The venue is closed.")
    assert "closed" not in workshop.format_answer(result, {}).lower()
    evidence = workshop.format_answer(result, {"https://example.org/hours": "Visitor hours"})
    assert all(term in evidence for term in ("closed", "Visitor hours", "https://example.org/hours"))


def test_step_08_follow_up():
    history = [{"role": "user", "content": "Is it open?"}]
    workshop.remember_answer(history, "Opening time is unverified.")
    assert history == [{"role": "user", "content": "Is it open?"},
                       {"role": "assistant", "content": "Opening time is unverified."}]
