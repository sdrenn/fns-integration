from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app import app


def test_bind_phone():
    req = {
        "fio": "test",
        "phone": "+79990000001",
        "permissions": ["INCOME_LIST"],
    }
    with patch("app.api.users.api.bind_task", new=AsyncMock()) as mock_task:
        with TestClient(app) as client:
            response = client.post("/api/users/bind", json=req)
    assert response.status_code == 200
    assert response.json() == {"msg": "task created"}
    mock_task.assert_called_once()


def test_bind_inn():
    req = {
        "fio": "test",
        "inn": "123456789012",
        "permissions": ["INCOME_LIST"],
    }
    with patch("app.api.users.api.bind_task", new=AsyncMock()):
        with TestClient(app) as client:
            response = client.post("/api/users/bind", json=req)
    assert response.status_code == 200
    assert response.json() == {"msg": "task created"}


def test_bind_phone_invalid():
    req = {"fio": "test", "phone": "123", "permissions": ["INCOME_LIST"]}
    with TestClient(app) as client:
        response = client.post("/api/users/bind", json=req)
    assert response.status_code == 422


def test_get_user_not_found():
    with TestClient(app) as client:
        response = client.get("/api/users/000000000000")
    assert response.status_code == 404
