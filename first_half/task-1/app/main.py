from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path

from app.agent import (
    RUNS,
    create_run,
    execute_agent,
    get_run,
    is_blocked,
    review_action,
)


BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="AI Agent Reasoning UI",
    description="Live agent execution and human approval dashboard",
    version="1.0.0",
)

app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static",
)


class GoalRequest(BaseModel):
    goal: str


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "templates" / "index.html")


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "AI Agent Reasoning UI",
    }


@app.post("/runs")
async def start_run(
    request: GoalRequest,
    background_tasks: BackgroundTasks,
):
    goal = request.goal.strip()

    if not goal:
        raise HTTPException(
            status_code=400,
            detail="Please enter a goal.",
        )

    if is_blocked(goal):
        raise HTTPException(
            status_code=400,
            detail="Blocked request: This goal violates safety rules.",
        )

    run = create_run(goal)

    background_tasks.add_task(
        execute_agent,
        run["run_id"],
    )

    return {
        "message": "Agent started successfully.",
        "run_id": run["run_id"],
        "status": run["status"],
    }


@app.get("/runs")
def list_runs():
    return {
        "count": len(RUNS),
        "runs": list(RUNS.values()),
    }


@app.get("/runs/{run_id}")
def run_details(run_id: str):
    run = get_run(run_id)

    if not run:
        raise HTTPException(
            status_code=404,
            detail="Run not found.",
        )

    return run


@app.post("/runs/{run_id}/approve")
async def approve_run(run_id: str):
    success, message = await review_action(
        run_id,
        "approve",
    )

    if not success:
        raise HTTPException(
            status_code=400,
            detail=message,
        )

    return {
        "message": message,
        "run": get_run(run_id),
    }


@app.post("/runs/{run_id}/reject")
async def reject_run(run_id: str):
    success, message = await review_action(
        run_id,
        "reject",
    )

    if not success:
        raise HTTPException(
            status_code=400,
            detail=message,
        )

    return {
        "message": message,
        "run": get_run(run_id),
    }