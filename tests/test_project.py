from datetime import date
import pytest
from pydantic import ValidationError
from travel_lab.profile_model import TravelerProfile, TravelReport
from travel_lab.tools import event_fits, preparation_followup
from travel_lab.evaluator import evaluate
from travel_lab.travel_agent import build_agent

def test_profile_rejects_reversed_dates():
    with pytest.raises(ValidationError):
        TravelerProfile(area="Springfield",country="US",start_date="2027-05-12",end_date="2027-05-10",budget="moderate")

def test_missing_country():
    with pytest.raises(ValidationError):
        TravelerProfile(area="12345",country="",start_date="2027-05-10",end_date="2027-05-12",budget="moderate")

def test_stale_event_and_inclusive_end():
    assert not event_fits(date(2026,5,11),date(2027,5,10),date(2027,5,12))
    assert event_fits(date(2027,5,12),date(2027,5,10),date(2027,5,12))

def test_unknown_preparation():
    assert "Ask the venue" in preparation_followup("gluten-free", "unknown")

def test_sdk_construction_without_key():
    agent=build_agent("configured-at-live-runtime")
    assert agent.tools[0].__class__.__name__ == "WebSearchTool"
    assert agent.output_type is TravelReport

def test_evaluator_detects_missing_sources():
    report=TravelReport(options=[dict(title="Example",why_it_fits="Fixture",source_urls=[],observed_on="2026-12-01",uncertainties=[],menu_claim="no clear claim",preparation_evidence="unknown")],unresolved_questions=[])
    assert len(evaluate(report)) == 2

def test_missing_location_and_dates_are_questions():
    from travel_lab.profile_model import clarification_questions
    questions = clarification_questions({"area": "Springfield"})
    assert len(questions) == 4
    assert any("country" in q.lower() for q in questions)
    assert any("ambiguity" in q for q in questions)
