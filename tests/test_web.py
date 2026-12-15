from types import SimpleNamespace

from travel_lab.providers.openai_web import live_answer
from travel_lab.profile_model import TravelerProfile
from web import answer_request, fixture_answer


def trip_data():
    return {
        "area": "York", "country": "United Kingdom", "location_confirmed": True,
        "start_date": "2027-05-10", "end_date": "2027-05-12", "budget": "moderate",
    }


def test_fixture_works_with_no_credentials_or_workshop_implementation(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    status, result = answer_request({"profile": trip_data(), "question": "Café options?"})
    assert status == 200
    assert result == fixture_answer()


def test_web_rejects_unconfirmed_and_invalid_trips_before_research():
    def unexpected_request(*args):
        raise AssertionError("Invalid input reached research")
    for update in ({"location_confirmed": False}, {"end_date": "2027-05-09"}):
        assert answer_request({"profile": trip_data() | update, "question": "Museum?"}, unexpected_request)[0] == 400


def test_openai_browser_flow_sends_profile_and_returns_provider_citations(monkeypatch):
    async def simulated_turn(agent, messages):
        assert agent.model == "offline-model"
        assert agent.tools[0].__class__.__name__ == "WebSearchTool"
        assert agent.model_settings.store is False
        assert "York" in messages[0]["content"]
        assert messages[1]["content"] == "Museum?"
        annotation = SimpleNamespace(type="url_citation", url="https://example.com/museum", title="Museum")
        content = SimpleNamespace(type="output_text", annotations=[annotation])
        item = SimpleNamespace(type="message", content=[content])
        return SimpleNamespace(final_output="Check the museum's holiday hours.",
                               raw_responses=[SimpleNamespace(output=[item])])

    monkeypatch.setenv("OPENAI_MODEL", "offline-model")
    monkeypatch.setattr("travel_lab.providers.openai_web.run_turn", simulated_turn)
    result = live_answer("Museum?", TravelerProfile.model_validate(trip_data()))
    assert result["mode"] == "openai"
    assert result["sources"] == [{"title": "Museum", "url": "https://example.com/museum"}]
    assert "holiday hours" in result["answer"]
    assert result["observed_on"]
