import uuid

import pytest
import requests

BASE_URL = "https://petstore.swagger.io/v2"


def make_pet_payload(name="doggie"):
    """Build a valid Pet body (name and photoUrls are required by the spec) with a unique id."""
    return {
        "id": uuid.uuid4().int % 10**12,
        "category": {"id": 1, "name": "Dogs"},
        "name": name,
        "photoUrls": ["https://example.com/doggie.jpg"],
        "tags": [{"id": 1, "name": "friendly"}],
        "status": "available",
    }


@pytest.fixture
def created_pet():
    """Add a new pet before the test and delete it afterwards."""
    payload = make_pet_payload()
    response = requests.post(f"{BASE_URL}/pet", json=payload)
    assert response.status_code == 200
    yield payload
    requests.delete(f"{BASE_URL}/pet/{payload['id']}")


def test_add_pet_returns_created_pet(created_pet):
    # Re-send the same payload shape to check the body returned by POST /pet
    response = requests.post(f"{BASE_URL}/pet", json=created_pet)
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created_pet["id"]
    assert body["name"] == created_pet["name"]
    assert body["photoUrls"] == created_pet["photoUrls"]
    assert body["status"] == "available"


def test_added_pet_can_be_viewed_by_id(created_pet):
    # The manager can view the pet that was just created
    response = requests.get(f"{BASE_URL}/pet/{created_pet['id']}")
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created_pet["id"]
    assert body["name"] == created_pet["name"]
    assert body["category"] == created_pet["category"]
    assert body["tags"] == created_pet["tags"]
    assert body["status"] == created_pet["status"]


def test_two_new_pets_get_different_ids():
    # Each new pet is unique: two pets added get two separate records
    first = make_pet_payload(name="first-pet")
    second = make_pet_payload(name="second-pet")
    try:
        assert requests.post(f"{BASE_URL}/pet", json=first).status_code == 200
        assert requests.post(f"{BASE_URL}/pet", json=second).status_code == 200

        first_view = requests.get(f"{BASE_URL}/pet/{first['id']}").json()
        second_view = requests.get(f"{BASE_URL}/pet/{second['id']}").json()

        assert first_view["id"] != second_view["id"]
        assert first_view["name"] == "first-pet"
        assert second_view["name"] == "second-pet"
    finally:
        requests.delete(f"{BASE_URL}/pet/{first['id']}")
        requests.delete(f"{BASE_URL}/pet/{second['id']}")


def test_view_pet_that_was_never_added_returns_404():
    # An id that was never created must not be found
    unused_id = make_pet_payload()["id"]
    response = requests.get(f"{BASE_URL}/pet/{unused_id}")
    assert response.status_code == 404


def test_add_pet_with_invalid_input_returns_405():
    # The specification documents 405 "Invalid input" for POST /pet
    response = requests.post(
        f"{BASE_URL}/pet",
        data="this is not a valid pet",
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 405