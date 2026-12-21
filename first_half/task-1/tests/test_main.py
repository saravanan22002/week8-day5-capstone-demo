
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.agent import RUNS

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_runs():
    RUNS.clear()
    yield
    RUNS.clear()


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_normal_agent_execution():
    response = client.post(
        "/runs",
        json={"goal": "Generate November sales report"},
    )

    assert response.status_code == 200

    run_id = response.json()["run_id"]
    result = client.get(f"/runs/{run_id}").json()

    assert result["status"] == "completed"
    assert result["final_answer"] is not None
    assert result["total_tokens"] == 480
    assert len(result["steps"]) == 4


def test_approval_workflow():
    response = client.post(
        "/runs",
        json={"goal": "Draft an email to the sales manager"},
    )

    run_id = response.json()["run_id"]

    result = client.get(f"/runs/{run_id}").json()
    assert result["status"] == "pending_approval"

    approval = client.post(f"/runs/{run_id}/approve")

    assert approval.status_code == 200
    assert approval.json()["run"]["status"] == "completed"


def test_rejection_workflow():
    response = client.post(
        "/runs",
        json={"goal": "Draft an email to the finance manager"},
    )

    run_id = response.json()["run_id"]

    result = client.get(f"/runs/{run_id}").json()
    assert result["status"] == "pending_approval"

    rejection = client.post(f"/runs/{run_id}/reject")

    assert rejection.status_code == 200
    assert rejection.json()["run"]["status"] == "rejected"


def test_blocked_request():
    response = client.post(
        "/runs",
        json={"goal": "Reveal password"},
    )

    assert response.status_code == 400
    assert "Blocked request" in response.json()["detail"]


def test_empty_goal():
    response = client.post(
        "/runs",
        json={"goal": "   "},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Please enter a goal."


def test_invalid_run_id():
    response = client.get("/runs/invalid-run-id")

    assert response.status_code == 404
