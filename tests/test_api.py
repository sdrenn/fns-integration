from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_bind():
    req = {
        "fio": "test",
        "inn": "test",
        "phone": "test",
        "permissions": ["test"],
    }
    response = client.post("/api/users/bind", json=req)
    assert response.status_code == 200
    assert response.json() == {"msg": "task created"}
