"""API tests using a mocked provider adapter."""

from fastapi.testclient import TestClient

from laboratory.api.routes import get_provider
from laboratory.app import create_app


class FakeOllamaProvider:
    base_url = "http://ollama.test"

    async def version(self) -> dict[str, str]:
        return {"version": "test-version"}

    async def list_models(self) -> list[dict[str, object]]:
        return [{"name": "example:latest", "size": 100}]

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        options: dict[str, object] | None = None,
    ) -> dict[str, object]:
        return {
            "model": model,
            "message": {"role": "assistant", "content": "Test reply"},
            "done": True,
            "eval_count": 12,
        }


def create_test_client() -> TestClient:
    app = create_app()
    app.dependency_overrides[get_provider] = lambda: FakeOllamaProvider()
    return TestClient(app)


def test_health_endpoint() -> None:
    with create_test_client() as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ollama_status_endpoint() -> None:
    with create_test_client() as client:
        response = client.get("/api/providers/ollama/status")

    assert response.status_code == 200
    assert response.json()["reachable"] is True
    assert response.json()["version"] == "test-version"


def test_models_endpoint() -> None:
    with create_test_client() as client:
        response = client.get("/api/providers/ollama/models")

    assert response.status_code == 200
    assert response.json()["models"][0]["name"] == "example:latest"


def test_playground_chat_endpoint() -> None:
    with create_test_client() as client:
        response = client.post(
            "/api/playground/chat",
            json={
                "model": "example:latest",
                "messages": [{"role": "user", "content": "Hi"}],
                "options": {"temperature": 0.5},
            },
        )

    assert response.status_code == 200
    assert response.json()["message"]["content"] == "Test reply"
    assert response.json()["eval_count"] == 12


def test_agent_run_accepts_and_records_user_goal() -> None:
    with create_test_client() as client:
        experiment = client.post(
            "/api/experiments",
            json={
                "name": "Goal test",
                "description": "",
                "config": {"world": {"width": 4, "height": 4, "resources": []}},
            },
        )
        assert experiment.status_code == 201
        response = client.post(
            f"/api/experiments/{experiment.json()['id']}/runs",
            json={
                "model": "example:latest",
                "goal": "Explore the world carefully.",
                "max_turns": 1,
                "seed": 3,
                "agents": [{"id": "agent-1", "name": "Ada", "x": 1, "y": 1}],
            },
        )

    assert response.status_code == 201
    events = response.json()["events"]
    started = next(event for event in events if event["type"] == "run_started")
    assert started["payload"]["goal"] == "Explore the world carefully."
    assert started["payload"]["agent_count"] == 1


def test_provider_registry_endpoint() -> None:
    with create_test_client() as client:
        response = client.get("/api/providers")

    assert response.status_code == 200
    assert response.json() == [
        {"id": "ollama", "name": "Ollama", "available": True}
    ]



def test_update_experiment_preserves_original_creation_time_and_updates_config() -> None:
    with create_test_client() as client:
        created = client.post(
            "/api/experiments",
            json={
                "name": "Initial simulation",
                "description": "First version",
                "config": {"world": {"width": 8, "height": 8, "resources": []}},
            },
        )
        assert created.status_code == 201
        original = created.json()
        updated = client.put(
            f"/api/experiments/{original['id']}",
            json={
                "name": "Updated simulation",
                "description": "Revised setup",
                "config": {
                    "world": {"width": 16, "height": 12, "resources": []},
                    "simulation": {"max_turns": 25},
                },
            },
        )

    assert updated.status_code == 200
    payload = updated.json()
    assert payload["name"] == "Updated simulation"
    assert payload["description"] == "Revised setup"
    assert payload["created_at"] == original["created_at"]
    assert payload["config"]["world"]["width"] == 16
    assert payload["config"]["simulation"]["max_turns"] == 25
    assert payload["updated_at"] >= original["updated_at"]


def test_update_experiment_returns_404_for_unknown_id() -> None:
    with create_test_client() as client:
        response = client.put(
            "/api/experiments/does-not-exist",
            json={"name": "Missing", "description": "", "config": {}},
        )

    assert response.status_code == 404
