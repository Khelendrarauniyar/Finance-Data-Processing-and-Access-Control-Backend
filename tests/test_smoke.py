from app.main import app

client = app.test_client()


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_user_creation_is_admin_only() -> None:
    response = client.post(
        "/users",
        json={"name": "A", "email": "a@example.com", "role": "viewer"},
    )
    assert response.status_code == 422
