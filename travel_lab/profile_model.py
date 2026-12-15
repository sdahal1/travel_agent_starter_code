from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, model_validator

class TravelerProfile(BaseModel):
    location_confirmed: bool = False
    area: str = Field(min_length=1)
    country: str = Field(min_length=2)
    start_date: date
    end_date: date
    budget: str = Field(min_length=1)
    interests: list[str] = Field(default_factory=list)
    mobility_preference: str = ""
    dietary_needs: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def dates_and_location(self):
        if not self.area.strip() or not self.country.strip():
            raise ValueError("Ask for an area and country; do not guess")
        if self.end_date < self.start_date:
            raise ValueError("End date must follow start date")
        return self

class Recommendation(BaseModel):
    title: str
    why_it_fits: str
    source_urls: list[str]
    observed_on: date
    uncertainties: list[str]
    menu_claim: Literal["gluten-friendly", "explicit gluten-free", "no clear claim"]
    preparation_evidence: str

class TravelReport(BaseModel):
    options: list[Recommendation]
    unresolved_questions: list[str]

def clarification_questions(raw: dict) -> list[str]:
    questions = []
    for field, question in [("area", "Which area or postal code do you mean?"), ("country", "Which country is that in?"), ("start_date", "What is your travel start date (YYYY-MM-DD)?"), ("end_date", "What is your travel end date (YYYY-MM-DD)?")]:
        if not str(raw.get(field, "")).strip():
            questions.append(question)
    if not raw.get("location_confirmed", False):
        questions.append("Please confirm the exact city/region or postal code and country; set location_confirmed only after resolving ambiguity.")
    return questions
