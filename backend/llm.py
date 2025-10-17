import os
import re
from datetime import datetime, timedelta
from typing import List, Dict

def _parse_duration_days(goal: str, prefer_days: int | None) -> int:
    # detect phrases like 'in 2 weeks', 'for 10 days', 'in 1 month'
    if prefer_days:
        return max(1, prefer_days)
    goal_l = goal.lower()
    m = re.search(r'(\d+)\s*day', goal_l)
    if m:
        return int(m.group(1))
    m = re.search(r'(\d+)\s*week', goal_l)
    if m:
        return int(m.group(1)) * 7
    m = re.search(r'(\d+)\s*month', goal_l)
    if m:
        return int(m.group(1)) * 30
    # default
    return 14

def _auto_phases(goal: str) -> List[str]:
    # Lightweight heuristic phases
    return [
        "Clarify scope & success criteria",
        "Research & resource gathering",
        "High-level plan & milestones",
        "Task breakdown & dependencies",
        "Execution sprint",
        "Testing / QA / Review",
        "Launch & Post-launch follow-up"
    ]

def heuristic_plan(goal: str, prefer_days: int | None) -> Dict:
    total_days = _parse_duration_days(goal, prefer_days)
    today = datetime.now().date()
    phases = _auto_phases(goal)
    n = len(phases)

    # allocate days: front-load planning, leave buffer for QA
    alloc = [max(1, int(total_days*0.1)), max(1, int(total_days*0.15)), max(1, int(total_days*0.1)),
             max(1, int(total_days*0.15)), max(1, int(total_days*0.3)), max(1, int(total_days*0.15)),
             1]
    # normalize to total_days
    diff = total_days - sum(alloc)
    alloc[-1] += diff

    tasks = []
    cur = today
    for i, (name, days) in enumerate(zip(phases, alloc), start=1):
        start = cur
        end = cur + timedelta(days=max(1, days)) - timedelta(days=1)
        tasks.append({
            "id": i,
            "title": name,
            "description": f"Auto-generated step for: {goal}",
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "depends_on": [i-1] if i > 1 else [],
            "status": "pending"
        })
        cur = end + timedelta(days=1)

    return {
        "goal": goal,
        "total_duration_days": total_days,
        "tasks": tasks
    }

def generate_plan(goal: str, prefer_days: int | None = None) -> Dict:
    # Try OpenAI if key is present, otherwise use heuristic
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not openai_key:
        return heuristic_plan(goal, prefer_days)

    try:
        # Lazy import to avoid dependency unless available
        import openai  # type: ignore
        openai.api_key = openai_key
        system = "You are a project planner AI. Return concise JSON with tasks list & dependencies."
        user = f"Break this goal into 6-10 actionable tasks with start_date, end_date (YYYY-MM-DD) and dependencies (ids). Prefer a total duration of {prefer_days or 'auto'} days. Goal: {goal}"
        resp = openai.chat.completions.create(
            model=os.getenv("MODEL_NAME", "gpt-4o-mini"),
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": user}],
            response_format={"type": "json_object"}
        )
        content = resp.choices[0].message.content
        import json
        parsed = json.loads(content)
        # Ensure minimal schema
        parsed.setdefault("goal", goal)
        return parsed
    except Exception:
        # Fallback to heuristic if any error
        return heuristic_plan(goal, prefer_days)