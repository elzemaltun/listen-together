"""Tests for the REST endpoints, using FastAPI's test client (no real server needed)."""

import pytest
from fastapi.testclient import TestClient
from pathlib import Path

from app.main import create_app
from app.storage.catalogue import get_tracks


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


def test_create_room(client):
    response = client.post("/rooms", json={"username": "elzem"})
    assert response.status_code == 201
    body = response.json()
    assert body["host"] == "elzem"
    assert body["participants"] == ["elzem"]


def test_join_room(client):
    code = client.post("/rooms", json={"username": "elzem"}).json()["code"]
    response = client.post(f"/rooms/{code}/join", json={"username": "marco"})
    assert response.status_code == 200
    assert response.json()["participants"] == ["elzem", "marco"]


def test_get_room(client):
    code = client.post("/rooms", json={"username": "elzem"}).json()["code"]
    response = client.get(f"/rooms/{code}")
    assert response.status_code == 200
    assert response.json()["code"] == code


def test_join_unknown_room_returns_404(client):
    response = client.post("/rooms/NOPE00/join", json={"username": "marco"})
    assert response.status_code == 404


def test_join_with_taken_username_returns_409(client):
    code = client.post("/rooms", json={"username": "elzem"}).json()["code"]
    response = client.post(f"/rooms/{code}/join", json={"username": "elzem"})
    assert response.status_code == 409


def test_empty_username_is_rejected(client):
    response = client.post("/rooms", json={"username": ""})
    assert response.status_code == 422


def test_add_to_queue(client):
    code = client.post("/rooms", json={"username": "elzem"}).json()["code"]
    response = client.post(f"/rooms/{code}/queue", json={"track_id": "2"})
    assert response.status_code == 200
    assert response.json()["queue"] == ["2"]

    response = client.post(f"/rooms/{code}/queue", json={"track_id": "3"})
    assert response.status_code == 200
    assert response.json()["queue"] == ["2", "3"]


def test_add_unknown_track_to_queue_returns_404(client):
    code = client.post("/rooms", json={"username": "elzem"}).json()["code"]
    response = client.post(f"/rooms/{code}/queue", json={"track_id": "999"})
    assert response.status_code == 404

def test_play_pause(client):
    code = client.post("/rooms", json={"username": "elzem"}).json()["code"]
    client.post(f"/rooms/{code}/queue", json={"track_id": "2"})
    response = client.post(f"/rooms/{code}/play")
    assert response.status_code == 200
    assert response.json()["playback"]["is_playing"] is True
    assert response.json()["playback"]["track_id"] == "2"
    response = client.post(f"/rooms/{code}/pause")
    assert response.status_code == 200
    assert response.json()["playback"]["is_playing"] is False

def test_skip(client):
    code = client.post("/rooms", json={"username": "elzem"}).json()["code"]
    client.post(f"/rooms/{code}/queue", json={"track_id": "2"})
    client.post(f"/rooms/{code}/queue", json={"track_id": "3"})
    client.post(f"/rooms/{code}/play")
    response = client.post(f"/rooms/{code}/skip")
    assert response.status_code == 200
    assert response.json()["playback"]["track_id"] == "3"

def test_adding_song_notifies_connected_tab(client):
    code = client.post("/rooms", json={"username": "elzem"}).json()["code"]

    with client.websocket_connect(f"/rooms/{code}/ws") as tab:
        tab.receive_json()                         # 1st message: the room on connect

        client.post(f"/rooms/{code}/queue", json={"track_id": "3"})

        message = tab.receive_json()               # 2nd message: the broadcast
        assert message["type"] == "room_updated"
        assert message["room"]["queue"] == ["3"]

def test_vote_skip(client):
    code = client.post("/rooms", json={"username": "elzem"}).json()["code"]
    client.post(f"/rooms/{code}/join", json={"username": "marco"})
    client.post(f"/rooms/{code}/queue", json={"track_id": "2"})
    client.post(f"/rooms/{code}/play")

    response = client.post(f"/rooms/{code}/vote-skip", json={"username": "elzem"})
    assert response.status_code == 200
    assert response.json()["votes_to_skip"] == ["elzem"]
    assert response.json()["playback"]["track_id"] == "2"

    response = client.post(f"/rooms/{code}/vote-skip", json={"username": "marco"})
    assert response.status_code == 200
    # assert response.json()["votes_to_skip"] == ["elzem", "marco"]
    assert response.json()["playback"]["track_id"] is None  # track skipped


def test_every_catalogue_file_exists():
    for track in get_tracks():
        assert Path(track.file_path).exists(), f"missing file: {track.file_path}"