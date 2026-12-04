import pytest
import redis
from unittest.mock import patch
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_home_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Welcome to AWS DevOps Project" in response.data


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "unhealthy"


def test_application_info(client):
    response = client.get("/api/info")
    data = response.get_json()

    assert response.status_code == 200
    assert data["application"] == "AWS DevOps Project"
    assert data["version"] == "1.1.0"


def test_application_environment(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "staging")

    response = client.get("/api/info")

    assert response.status_code == 200
    assert response.get_json()["environment"] == "staging"


def test_visitor_counter(client):
    with patch("app.redis_client.incr", return_value=10) as mock_incr:

        response = client.get("/api/visits")

        assert response.status_code == 200
        assert response.get_json()["visitors"] == 10

        mock_incr.assert_called_once_with("visitors")


def test_redis_failure(client):
    with patch(
        "app.redis_client.incr",
        side_effect=redis.exceptions.ConnectionError(
            "Redis unavailable"
        )
    ):
        response = client.get("/api/visits")

        assert response.status_code == 503
        assert response.get_json()["error"] == "Redis service unavailable"