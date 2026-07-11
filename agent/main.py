"""FastAPI application — REST + WebSocket endpoints for the dashboard."""
import json
import asyncio
from pathlib import Path
from datetime import datetime, timezone

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).parent.parent / "static"

from agent.models import AgentRunRequest, DashboardData
from agent.agent import run_agent
from agent.tools import get_pipeline_runs, get_finance_metrics

app = FastAPI(title="Finance CI/CD Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# In-memory log store (replace with a DB for production)
_agent_logs: list[dict] = []


@app.get("/")
async def root():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health():
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


@app.get("/dashboard", response_model=DashboardData)
async def get_dashboard():
    """Single endpoint that returns all dashboard data."""
    pipelines = await get_pipeline_runs()
    metrics = get_finance_metrics()
    return {
        "pipelines": pipelines,
        "finance_metrics": metrics,
        "agent_logs": _agent_logs[-50:],  # last 50 entries
    }


@app.get("/pipelines")
async def get_pipelines():
    return await get_pipeline_runs()


@app.get("/finance")
async def get_finance():
    return get_finance_metrics()


@app.get("/logs")
async def get_logs():
    return _agent_logs[-100:]


@app.post("/agent/run")
async def agent_run(req: AgentRunRequest):
    """Run the agent and return all log entries when done."""
    logs = []
    async for entry in run_agent(req.instruction):
        _agent_logs.append(entry)
        logs.append(entry)
    return {"logs": logs}


@app.websocket("/ws/agent")
async def ws_agent(websocket: WebSocket):
    """WebSocket: stream agent log entries in real time."""
    await websocket.accept()
    try:
        data = await websocket.receive_text()
        payload = json.loads(data)
        instruction = payload.get("instruction", "Summarise current status.")

        async for entry in run_agent(instruction):
            _agent_logs.append(entry)
            await websocket.send_text(json.dumps(entry, default=str))

        await websocket.send_text(json.dumps({"type": "done"}))
    except WebSocketDisconnect:
        pass


@app.websocket("/ws/dashboard")
async def ws_dashboard(websocket: WebSocket):
    """WebSocket: push dashboard updates every 15 seconds."""
    await websocket.accept()
    try:
        while True:
            pipelines = await get_pipeline_runs()
            metrics = get_finance_metrics()
            payload = {
                "pipelines": pipelines,
                "finance_metrics": metrics,
            }
            await websocket.send_text(json.dumps(payload, default=str))
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        pass
