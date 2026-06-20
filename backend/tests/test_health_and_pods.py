from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_is_safe() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["app"] == "Dataquest"
    assert payload["status"] == "ok"
    assert isinstance(payload["oracle"]["configured"], bool)
    assert isinstance(payload["oracle"]["connected"], bool)
    assert "message" in payload["oracle"]
    assert payload["llm"]["provider"] in {"mock", "openai"}


def test_list_pods() -> None:
    response = client.get("/pods")

    assert response.status_code == 200
    payload = response.json()
    assert payload[0]["pod"] == "payments_checkout"


def test_get_pod() -> None:
    response = client.get("/pods/payments_checkout")

    assert response.status_code == 200
    payload = response.json()
    assert payload["display_name"] == "Payments Checkout"
