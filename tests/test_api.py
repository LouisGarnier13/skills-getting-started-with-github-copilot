import copy
import pytest
from fastapi.testclient import TestClient
from src.app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


def test_get_activities():
    res = client.get("/activities")
    assert res.status_code == 200
    data = res.json()
    assert "Chess Club" in data


def test_signup_success():
    email = "testuser@example.com"
    activity = "Chess Club"
    res = client.post(f"/activities/{activity}/signup?email={email}")
    assert res.status_code == 200
    assert email in activities[activity]["participants"]


def test_signup_duplicate():
    email = "duplicate@example.com"
    activity = "Programming Class"
    if email in activities[activity]["participants"]:
        activities[activity]["participants"].remove(email)
    res1 = client.post(f"/activities/{activity}/signup?email={email}")
    assert res1.status_code == 200
    res2 = client.post(f"/activities/{activity}/signup?email={email}")
    assert res2.status_code == 400


def test_delete_participant():
    email = "deleteme@example.com"
    activity = "Swimming Club"
    if email not in activities[activity]["participants"]:
        activities[activity]["participants"].append(email)
    res = client.delete(f"/activities/{activity}/participants?email={email}")
    assert res.status_code == 200
    assert email not in activities[activity]["participants"]


def test_delete_nonexistent():
    email = "noone@example.com"
    activity = "Math Olympiad"
    if email in activities[activity]["participants"]:
        activities[activity]["participants"].remove(email)
    res = client.delete(f"/activities/{activity}/participants?email={email}")
    assert res.status_code == 404
