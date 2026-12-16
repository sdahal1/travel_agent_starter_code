"""Validate the browser's trip before the planner receives it."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator


class UnknownDestination(ValueError):
    """The lab has no fictional data for this place."""


class TravelerProfile(BaseModel):
    # Trim spaces and keep only the fields this lab uses.
    model_config = ConfigDict(str_strip_whitespace=True)
    location_confirmed: StrictBool = False
    area: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=2, max_length=100)
    start_date: date
    end_date: date
    budget: str = Field(min_length=1, max_length=120)
    interests: list[str] = Field(default_factory=list)
    mobility_preference: str = ""
    dietary_needs: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_dates_and_place(self):
        # Python dates can be compared directly, even across months.
        if self.end_date < self.start_date or not self.location_confirmed:
            raise ValueError("Check the trip dates and confirm the place.")
        return self
