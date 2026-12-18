from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_bind_phone():
    req = {
        "fio": "test",
        "phone": "+79990000001",
        "permissions": ["INCOME_LIST"],
    }
    response = client.post("/api/users/bind", json=req)
    assert response.status_code == 200
    assert response.json() == {"msg": "task created"}


def test_bind_inn():
    req = {
        "fio": "test",
        "inn": "123",
        "permissions": ["INCOME_LIST"],
    }
    response = client.post("/api/users/bind", json=req)
    assert response.status_code == 200
    assert response.json() == {"msg": "task created"}
