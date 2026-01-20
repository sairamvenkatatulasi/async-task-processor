from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_submit_task():
    response = client.post("/tasks", json={
        "task_type": "test",
        "parameters": {}
    })
    assert response.status_code == 202
    assert "task_id" in response.json()
