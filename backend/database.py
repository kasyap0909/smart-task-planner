from typing import List, Optional
from sqlmodel import SQLModel, Field, create_engine, Session, select
from datetime import datetime
import os

DB_URL = os.environ.get("TASK_DB_URL", "sqlite:///smart_tasks.db")
engine = create_engine(DB_URL, echo=False)

class Goal(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    text: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    goal_id: int = Field(index=True)
    title: str
    description: Optional[str] = None
    start_date: str
    end_date: str
    depends_on: str = ""  # JSON string of int list
    status: str = "pending"

def init_db():
    SQLModel.metadata.create_all(engine)

def save_plan(goal_text: str, tasks: List[dict]) -> int:
    from json import dumps
    with Session(engine) as session:
        g = Goal(text=goal_text)
        session.add(g)
        session.commit()
        session.refresh(g)
        for t in tasks:
            session.add(Task(
                goal_id=g.id,
                title=t["title"],
                description=t.get("description"),
                start_date=t["start_date"],
                end_date=t["end_date"],
                depends_on=dumps(t.get("depends_on", [])),
                status=t.get("status", "pending"),
            ))
        session.commit()
        return g.id

def get_plan(goal_id: int) -> dict:
    from json import loads
    with Session(engine) as session:
        g = session.get(Goal, goal_id)
        if not g:
            return {}
        stmt = select(Task).where(Task.goal_id == goal_id).order_by(Task.id.asc())
        rows = session.exec(stmt).all()
        tasks = []
        for r in rows:
            tasks.append({
                "id": r.id,
                "title": r.title,
                "description": r.description,
                "start_date": r.start_date,
                "end_date": r.end_date,
                "depends_on": loads(r.depends_on or "[]"),
                "status": r.status
            })
        return {"goal": g.text, "tasks": tasks}