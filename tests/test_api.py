"""Tests through real HTTP requests, using FastAPI's in-memory test client."""

from fastapi.testclient import TestClient

from duo_chat_am.main import app

client = TestClient(app)


def test_create_and_join_a_room():
    created = client.post("/rooms", json={"name": "Asha"})
    assert created.status_code == 201
    seat = created.json()
    assert set(seat) == {"room_code", "member_id", "token"}

    joined = client.post(f"/rooms/{seat['room_code']}/join", json={})
    assert joined.status_code == 200
    assert joined.json()["room_code"] == seat["room_code"]


def test_third_person_gets_409():
    code = client.post("/rooms", json={}).json()["room_code"]
    client.post(f"/rooms/{code}/join", json={})

    response = client.post(f"/rooms/{code}/join", json={})
    assert response.status_code == 409
    assert response.json()["code"] == "ROOM_FULL"


def test_unknown_room_gets_404():
    response = client.post("/rooms/NOPE42/join", json={})
    assert response.status_code == 404
    assert response.json()["code"] == "ROOM_NOT_FOUND"


def test_name_longer_than_20_characters_is_rejected():
    response = client.post("/rooms", json={"name": "x" * 21})
    assert response.status_code == 422  # FastAPI's "your request body is invalid"
