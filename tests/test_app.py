from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app

client = TestClient(app)


@pytest.fixture(autouse=True)
def restore_activities():
    original = deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


def test_unfiltered_response_contains_all_activities():
    response = client.get("/activities")

    assert response.status_code == 200
    assert len(response.json()) == 9


def test_category_filter_returns_only_matching_activities():
    response = client.get("/activities", params={"category": "SPORTS"})

    assert response.status_code == 200
    assert response.json()
    assert all(activity["category"] == "sports" for activity in response.json().values())


def test_day_filter_returns_activities_meeting_that_day():
    response = client.get("/activities", params={"day": "Thursday"})

    assert response.status_code == 200
    assert "Programming Class" in response.json()
    assert "Art Club" in response.json()
    assert "Chess Club" not in response.json()


def test_category_and_day_filters_are_combined():
    response = client.get(
        "/activities",
        params={"category": "sports", "day": "Thursday"},
    )

    assert response.status_code == 200
    assert set(response.json()) == {"Soccer Team"}


@pytest.mark.parametrize(
    ("params", "message"),
    [
        ({"category": "music"}, "Invalid activity category"),
        ({"day": "Funday"}, "Invalid meeting day"),
    ],
)
def test_invalid_filters_are_rejected(params, message):
    response = client.get("/activities", params=params)

    assert response.status_code == 400
    assert response.json()["detail"] == message
