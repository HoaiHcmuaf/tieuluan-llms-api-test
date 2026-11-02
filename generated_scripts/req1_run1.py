import time

import pytest
import requests

BASE_URL = "https://petstore.swagger.io/v2"


def make_pet(pet_id, name="test-doggie"):
    """Build a valid Pet payload (name and photoUrls are required by the
spec)."""
    return {
        "id": pet_id,
        "category": {"id": 1, "name": "dogs"},
        "name": name,
        "photoUrls": ["https://example.com/doggie.jpg"],
        "tags": [{"id": 1, "name": "friendly"}],
        "status": "available",
    }


def new_unique_id():
    """Create an ID that is very unlikely to exist already."""
    return time.time_ns() // 1000


@pytest.fixture
def created_pet():
    """Add a pet before the test and delete it afterwards."""
    pet = make_pet(new_unique_id())
    response = requests.post(f"{BASE_URL}/pet", json=pet)
    assert response.status_code == 200
    yield pet
    requests.delete(f"{BASE_URL}/pet/{pet['id']}")


def test_add_pet_returns_created_pet(created_pet):
    # Re-send the same data to check the body returned by POST /pet.
    response = requests.post(f"{BASE_URL}/pet", json=created_pet)
    body = response.json()
    assert response.status_code == 200
    assert body["id"] == created_pet["id"]
    assert body["name"] == created_pet["name"]
    assert body["status"] == "available"


def test_created_pet_can_be_viewed(created_pet):
    response = requests.get(f"{BASE_URL}/pet/{created_pet['id']}")
    body = response.json()
    assert response.status_code == 200
    assert body["id"] == created_pet["id"]
    assert body["name"] == created_pet["name"]
    assert body["category"] == created_pet["category"]
    assert body["photoUrls"] == created_pet["photoUrls"]
    assert body["tags"] == created_pet["tags"]
    assert body["status"] == created_pet["status"]


def test_two_pets_get_different_ids():
    first = make_pet(new_unique_id(), "unique-pet-one")
    second = make_pet(new_unique_id() + 1, "unique-pet-two")
    try:
        assert requests.post(f"{BASE_URL}/pet", json=first).status_code == 200
        assert requests.post(f"{BASE_URL}/pet", json=second).status_code == 200

        first_view = requests.get(f"{BASE_URL}/pet/{first['id']}").json()
        second_view = requests.get(f"{BASE_URL}/pet/{second['id']}").json()

        # Each pet is stored separately under its own ID.
        assert first_view["id"] != second_view["id"]
        assert first_view["name"] == "unique-pet-one"
        assert second_view["name"] == "unique-pet-two"
    finally:
        requests.delete(f"{BASE_URL}/pet/{first['id']}")
        requests.delete(f"{BASE_URL}/pet/{second['id']}")


def test_view_pet_that_was_never_added_returns_404():
    response = requests.get(f"{BASE_URL}/pet/{new_unique_id()}")
    assert response.status_code == 404


def test_view_pet_with_invalid_id_is_rejected():
    # The spec says an invalid ID gives 400 (the live server may answer 404).
    response = requests.get(f"{BASE_URL}/pet/not-a-number")
    assert response.status_code in (400, 404)


def test_add_pet_with_invalid_body_is_rejected():
    # The spec says invalid input gives 405 (the live server may answer 400).
    response = requests.post(
        f"{BASE_URL}/pet",
        data="this is not valid json",
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code in (400, 405)

