from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class AgentRunRequest(BaseModel):
    instruction: str


class PipelineRun(BaseModel):
    id: str
    name: str
    status: str           # "success" | "failure" | "running" | "pending"
    branch: str
    triggered_at: datetime
    duration_seconds: Optional[int] = None
    url: Optional[str] = None


class FinanceMetric(BaseModel):
    label: str
    value: float
    unit: str             # "USD" | "%" | etc.
    trend: str            # "up" | "down" | "flat"
    change_pct: float


class AgentLogEntry(BaseModel):
    id: str
    timestamp: datetime
    level: str            # "info" | "tool_call" | "error" | "result"
    message: str
    tool_name: Optional[str] = None


class DashboardData(BaseModel):
    pipelines: List[PipelineRun]
    finance_metrics: List[FinanceMetric]
    agent_logs: List[AgentLogEntry]
