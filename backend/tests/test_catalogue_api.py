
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

def test_audio_supports_seeking(client):
    # The browser asks for part of the file when it jumps into a song
    response = client.get("/audio/waltz-op34-no3.mp3", headers={"Range": "bytes=0-99"})
    assert response.status_code == 206      # 206 = Partial Content
    assert len(response.content) == 100