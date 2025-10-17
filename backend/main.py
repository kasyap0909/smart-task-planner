from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.schemas import PlanRequest, PlanResponse, Task
from backend.llm import generate_plan
from backend.database import init_db, save_plan, get_plan

app = FastAPI(title="Smart Task Planner", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB
init_db()

@app.post("/plan", response_model=PlanResponse)
def plan_endpoint(req: PlanRequest):
    plan = generate_plan(req.goal, req.prefer_days)
    if req.save:
        goal_id = save_plan(plan["goal"], plan["tasks"])
        plan["goal_id"] = goal_id
    # pydantic validation/shape
    tasks = [Task(**t) for t in plan["tasks"]]
    return PlanResponse(goal=plan["goal"], total_duration_days=plan["total_duration_days"], tasks=tasks)

@app.get("/plan/{goal_id}")
def get_saved_plan(goal_id: int):
    data = get_plan(goal_id)
    if not data:
        raise HTTPException(status_code=404, detail="Plan not found")
    return data