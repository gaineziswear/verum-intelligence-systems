from pydantic import BaseModel, Field, field_validator, model_validator

class FootballForecastRequest(BaseModel):
    event_id: str = Field(min_length=1, max_length=160)
    competition: str = Field(min_length=1, max_length=160)
    home_team: str = Field(min_length=1, max_length=160)
    away_team: str = Field(min_length=1, max_length=160)
    home_attack: float = Field(gt=0, le=5)
    home_defence: float = Field(gt=0, le=5)
    away_attack: float = Field(gt=0, le=5)
    away_defence: float = Field(gt=0, le=5)
    league_avg_goals_per_team: float = Field(gt=0.1, le=4)
    home_advantage: float = Field(default=1.08, gt=0.5, le=2)
    @model_validator(mode="after")
    def teams_must_differ(self):
        if self.home_team.strip().casefold() == self.away_team.strip().casefold(): raise ValueError("Home and away teams must be different.")
        return self

class RaceParticipant(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    rating: float = Field(ge=0, le=1000)

class RacingForecastRequest(BaseModel):
    event_id: str = Field(min_length=1, max_length=160)
    venue: str = Field(min_length=1, max_length=160)
    race_name: str = Field(min_length=1, max_length=160)
    participants: list[RaceParticipant] = Field(min_length=2, max_length=40)
    temperature: float = Field(default=8.0, gt=0.1, le=100)
    @field_validator("participants")
    @classmethod
    def unique_names(cls, participants):
        names = [p.name.strip().casefold() for p in participants]
        if len(set(names)) != len(names): raise ValueError("Participant names must be unique.")
        return participants

class OutcomeRequest(BaseModel): outcome: dict = Field(min_length=1)
class ResearchReviewRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)
    context: str = Field(min_length=10, max_length=20000)
