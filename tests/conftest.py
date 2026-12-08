import pytest
from fastapi.testclient import TestClient
from task4.main import app, get_settings, get_store, get_llm, Settings, SessionStore, MockLLM

@pytest.fixture
def client():
    app.dependency_overrides[get_settings] = lambda: Settings()
    app.dependency_overrides[get_store] = lambda: SessionStore()
    app.dependency_overrides[get_llm] = lambda: MockLLM()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def auth_headers():
    return {"x-api-key": "change-this-demo-key"}
