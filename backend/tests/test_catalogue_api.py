
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.storage.catalogue import get_tracks


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


def test_catalogue_endpoint(client):
    response = client.get("/catalogue")
    assert response.status_code == 200 
    assert len(response.json()) == len(get_tracks())