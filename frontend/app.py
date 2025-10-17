import streamlit as st
import requests
from datetime import datetime

st.set_page_config(page_title="Smart Task Planner", page_icon="📝", layout="centered")
st.title("📝 Smart Task Planner")

with st.form("planner"):
    goal = st.text_input("Enter your goal", placeholder="e.g., Launch a product in 2 weeks")
    prefer_days = st.number_input("Preferred total duration (days, optional)", min_value=1, value=14, step=1)
    save = st.checkbox("Save plan to database", value=False)
    submitted = st.form_submit_button("Generate Plan")
    api_url = st.text_input("Backend API URL", value="http://127.0.0.1:8000")

if submitted and goal.strip():
    try:
        resp = requests.post(f"{api_url}/plan", json={
            "goal": goal.strip(),
            "prefer_days": prefer_days,
            "save": save
        }, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        st.success("Plan generated!")
        st.write(f"**Goal:** {data.get('goal')}")
        st.write(f"**Total Duration (days):** {data.get('total_duration_days')}")
        tasks = data.get("tasks", [])
        if tasks:
            # Show as table
            st.subheader("Tasks")
            st.dataframe(tasks, use_container_width=True)
            # Simple Gantt-like view
            st.subheader("Timeline (text)")
            for t in tasks:
                st.write(f"{t['id']:02d}. {t['title']} — {t['start_date']} → {t['end_date']} deps={t.get('depends_on', [])}")
        if save and data.get("goal_id"):
            st.info(f"Saved with goal_id: {data['goal_id']} (you can GET /plan/{data['goal_id']})")
    except Exception as e:
        st.error(f"Error: {e}")
else:
    st.caption("Tip: Works even without an API key using the built-in heuristic planner.")