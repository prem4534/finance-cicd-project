"""CI/CD tools that the Claude agent can call."""
import httpx
from datetime import datetime, timezone
from agent.config import GITHUB_TOKEN, GITHUB_OWNER, GITHUB_REPO

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
}

BASE = "https://api.github.com"


async def get_pipeline_runs() -> list[dict]:
    """Fetch the latest workflow runs from GitHub Actions."""
    if not GITHUB_TOKEN or not GITHUB_OWNER or not GITHUB_REPO:
        return _mock_pipeline_runs()

    url = f"{BASE}/repos/{GITHUB_OWNER}/{GITHUB_REPO}/actions/runs?per_page=10"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, headers=HEADERS, timeout=10)
        if resp.status_code != 200:
            return _mock_pipeline_runs()
        data = resp.json()
        runs = []
        for r in data.get("workflow_runs", []):
            status = r.get("conclusion") or r.get("status", "pending")
            start = r.get("run_started_at") or r.get("created_at")
            end = r.get("updated_at")
            duration = None
            if start and end:
                fmt = "%Y-%m-%dT%H:%M:%SZ"
                try:
                    duration = int(
                        (datetime.strptime(end, fmt) - datetime.strptime(start, fmt))
                        .total_seconds()
                    )
                except Exception:
                    pass
            runs.append({
                "id": str(r["id"]),
                "name": r.get("name", "Workflow"),
                "status": status,
                "branch": r.get("head_branch", "main"),
                "triggered_at": start or datetime.now(timezone.utc).isoformat(),
                "duration_seconds": duration,
                "url": r.get("html_url"),
            })
        return runs


async def trigger_pipeline(workflow_id: str = "main.yml", ref: str = "main") -> dict:
    """Trigger a GitHub Actions workflow."""
    if not GITHUB_TOKEN or not GITHUB_OWNER or not GITHUB_REPO:
        return {"status": "triggered (mock)", "workflow": workflow_id, "ref": ref}

    url = f"{BASE}/repos/{GITHUB_OWNER}/{GITHUB_REPO}/actions/workflows/{workflow_id}/dispatches"
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, headers=HEADERS, json={"ref": ref}, timeout=10)
        if resp.status_code == 204:
            return {"status": "triggered", "workflow": workflow_id, "ref": ref}
        return {"status": "error", "detail": resp.text}


def _mock_pipeline_runs() -> list[dict]:
    now = datetime.now(timezone.utc).isoformat()
    return [
        {"id": "1", "name": "Build & Test",      "status": "success", "branch": "main",    "triggered_at": now, "duration_seconds": 142, "url": None},
        {"id": "2", "name": "Deploy to Staging", "status": "running", "branch": "develop", "triggered_at": now, "duration_seconds": None, "url": None},
        {"id": "3", "name": "Finance Report",    "status": "failure", "branch": "main",    "triggered_at": now, "duration_seconds": 30,  "url": None},
        {"id": "4", "name": "Lint & Format",     "status": "success", "branch": "feature/dashboard", "triggered_at": now, "duration_seconds": 55, "url": None},
    ]
