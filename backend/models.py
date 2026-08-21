from pydantic import BaseModel, Field


class LearningEvent(BaseModel):
    user_id: str = "student-1"
    user_name: str = "Amogha"
    event_type: str
    item_name: str = "Demo item"


class EventResult(BaseModel):
    event_type: str
    xp_earned: int
    total_xp: int
    badges: list[str]
    notification_attempted: bool
    oasis_attempted: bool
    messages: list[str] = Field(default_factory=list)
