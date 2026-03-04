from fastapi.testclient import TestClient
from src.app import app, activities

client = TestClient(app)


def reset_activities():
    # restore activities to known state for each test
    activities.clear()
    activities.update({
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"],
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"],
        },
        "Gym Class": {
            "description": "Physical education and sports activities",
            "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
            "max_participants": 30,
            "participants": ["john@mergington.edu", "olivia@mergington.edu"],
        },
    })


# run reset before each test

from pytest import fixture


@fixture(autouse=True)
def prepare_activity_db():
    reset_activities()
    yield


def test_get_activities_returns_data():
    resp = client.get("/activities")
    assert resp.status_code == 200
    data = resp.json()
    assert "Chess Club" in data
    assert data["Chess Club"]["max_participants"] == 12


def test_signup_adds_participant():
    email = "test@mergington.edu"
    resp = client.post(f"/activities/Chess%20Club/signup?email={email}")
    assert resp.status_code == 200
    assert "Signed up" in resp.json()["message"]

    # verify the participant was actually added
    get_resp = client.get("/activities")
    assert email in get_resp.json()["Chess Club"]["participants"]


def test_remove_participant():
    email = "michael@mergington.edu"
    # ensure initial participant present
    assert email in activities["Chess Club"]["participants"]

    resp = client.delete(f"/activities/Chess%20Club/participants?email={email}")
    assert resp.status_code == 200
    assert "Removed" in resp.json()["message"]

    # check participant removed from in-memory store
    assert email not in activities["Chess Club"]["participants"]


def test_signup_nonexistent_activity():
    resp = client.post("/activities/Nonexistent/signup?email=foo@bar")
    assert resp.status_code == 404


def test_remove_nonexistent_participant():
    resp = client.delete(
        "/activities/Chess%20Club/participants?email=not-registered@mergington.edu"
    )
    assert resp.status_code == 404
