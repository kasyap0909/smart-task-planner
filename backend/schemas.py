from typing import List, Optional
from pydantic import BaseModel, Field

class Task(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    start_date: str
    end_date: str
    depends_on: List[int] = Field(default_factory=list)
    status: str = "pending"  # pending, in_progress, done

class PlanResponse(BaseModel):
    goal: str
    total_duration_days: int
    tasks: List[Task]

class PlanRequest(BaseModel):
    goal: str
    prefer_days: Optional[int] = None  # optional preferred duration in days (e.g., 14)
    save: bool = False