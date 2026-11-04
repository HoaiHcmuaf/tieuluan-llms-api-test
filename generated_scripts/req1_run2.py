import time

import pytest
import requests

BASE_URL = "https://petstore.swagger.io/v2"


def make_unique_id():
    # Time-based ID so every test run creates a different pet
    return int(time.time() * 1000)


def build_pet(pet_id, name="doggie"):
    # Pet body with the required fields (name, photoUrls) plus optional ones
    return {
        "id": pet_id,
        "category": {"id": 1, "name": "dogs"},
        "name": name,
        "photoUrls": ["https://example.com/photo.jpg"],
        "tags": [{"id": 1, "name": "friendly"}],
        "status": "available",
    }


@pytest.fixture
def created_pet():
    # Create one pet before a test and remove it afterwards
    pet = build_pet(make_unique_id(), name="fixture-pet")
    response = requests.post(f"{BASE_URL}/pet", json=pet)
    assert response.status_code == 200
    yield pet
    requests.delete(f"{BASE_URL}/pet/{pet['id']}")


def test_add_pet_returns_created_pet():
    pet = build_pet(make_unique_id(), name="new-pet")
    response = requests.post(f"{BASE_URL}/pet", json=pet)
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == pet["id"]
    assert body["name"] == pet["name"]
    assert body["photoUrls"] == pet["photoUrls"]
    assert body["status"] == "available"
    requests.delete(f"{BASE_URL}/pet/{pet['id']}")


def test_created_pet_can_be_viewed(created_pet):
    response = requests.get(f"{BASE_URL}/pet/{created_pet['id']}")
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created_pet["id"]
    assert body["name"] == created_pet["name"]
    assert body["category"] == created_pet["category"]
    assert body["photoUrls"] == created_pet["photoUrls"]
    assert body["tags"] == created_pet["tags"]
    assert body["status"] == created_pet["status"]


def test_two_created_pets_are_unique():
    first = build_pet(make_unique_id(), name="first-pet")
    second = build_pet(first["id"] + 1, name="second-pet")
    for pet in (first, second):
        assert requests.post(f"{BASE_URL}/pet", json=pet).status_code == 200

    first_body = requests.get(f"{BASE_URL}/pet/{first['id']}").json()
    second_body = requests.get(f"{BASE_URL}/pet/{second['id']}").json()
    # Each pet has its own ID and keeps its own data
    assert first_body["id"] != second_body["id"]
    assert first_body["name"] == "first-pet"
    assert second_body["name"] == "second-pet"

    for pet in (first, second):
        requests.delete(f"{BASE_URL}/pet/{pet['id']}")


def test_get_pet_that_does_not_exist_returns_404():
    # An ID that was never created is not found
    response = requests.get(f"{BASE_URL}/pet/{make_unique_id()}")
    assert response.status_code == 404


def test_get_pet_with_invalid_id_returns_error():
    # A non-numeric ID is invalid (spec: 400 Invalid ID supplied)
    response = requests.get(f"{BASE_URL}/pet/not-a-number")
    assert response.status_code == 400