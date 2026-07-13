import os
import time

os.environ["NAVIGATION_MODE"] = "mock"

from fastapi.testclient import TestClient

from main import app, navigation_service


client = TestClient(app)


def setup_function():
    navigation_service.tasks.clear()


def create_task():
    response = client.post("/api/navigation/tasks", json={"product_id": "T001", "shelf_id": "shelf_A01"})
    assert response.status_code == 200
    return response.json()["task_id"]


def test_create_and_query_navigation_task():
    task_id = create_task()
    response = client.get(f"/api/navigation/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["route_id"] == "route_01"
    assert response.json()["status"] == "accepted"


def test_mock_navigation_reaches_arrived_without_sleep():
    task_id = create_task()
    navigation_service.tasks[task_id].created_at = time.time() - 20
    response = client.get(f"/api/navigation/tasks/{task_id}")
    assert response.json()["status"] == "arrived"
    assert response.json()["progress"] == 100


def test_cancel_navigation_task_is_idempotent():
    task_id = create_task()
    first = client.post(f"/api/navigation/tasks/{task_id}/cancel")
    second = client.post(f"/api/navigation/tasks/{task_id}/cancel")
    assert first.status_code == second.status_code == 200
    assert second.json()["status"] == "cancelled"


def test_unknown_shelf_returns_404():
    response = client.post("/api/navigation/tasks", json={"product_id": "T001", "shelf_id": "shelf_X99"})
    assert response.status_code == 404
    assert response.json()["detail"]["error_code"] == "SHELF_NOT_FOUND"


def test_navigation_health_reports_mock_mode():
    response = client.get("/api/navigation/health")
    assert response.status_code == 200
    assert response.json()["mode"] == "mock"
    assert response.json()["navigation_ready"] is True
