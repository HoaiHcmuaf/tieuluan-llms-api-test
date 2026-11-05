import pytest
import requests

BASE_URL = "https://petstore.swagger.io/v2"
VALID_STATUSES = ["available", "pending", "sold"]


def find_by_status(*statuses):
    """Call GET /pet/findByStatus with one or more status values (collectionFormat=multi)."""
    return requests.get(
        f"{BASE_URL}/pet/findByStatus",
        params={"status": list(statuses)},
        timeout=30,
    )


# Main success path: the customer looks for available pets
def test_find_available_pets_returns_200_and_json_list():
    response = find_by_status("available")
    assert response.status_code == 200
    assert "application/json" in response.headers.get("Content-Type", "")
    assert isinstance(response.json(), list)


def test_find_available_pets_returns_only_available_pets():
    response = find_by_status("available")
    assert response.status_code == 200
    pets = response.json()
    assert len(pets) > 0
    # every pet returned must have the requested status
    assert all(pet.get("status") == "available" for pet in pets)


# Each valid status in the specification is accepted and filters correctly
@pytest.mark.parametrize("status", VALID_STATUSES)
def test_find_by_each_valid_status_returns_matching_pets(status):
    response = find_by_status(status)
    assert response.status_code == 200
    pets = response.json()
    assert isinstance(pets, list)
    assert all(pet.get("status") == status for pet in pets)


# Returned pets follow the Pet schema (name and photoUrls are required)
def test_available_pets_follow_pet_schema():
    response = find_by_status("available")
    assert response.status_code == 200
    pets = response.json()
    assert len(pets) > 0
    for pet in pets:
        assert "name" in pet
        assert "photoUrls" in pet
        assert isinstance(pet["photoUrls"], list)


# Multiple status values can be combined in one request
def test_find_by_multiple_statuses_returns_only_those_statuses():
    response = find_by_status("available", "pending")
    assert response.status_code == 200
    pets = response.json()
    assert isinstance(pets, list)
    assert all(pet.get("status") in ("available", "pending") for pet in pets)


# Failure path: a status outside the enum must be rejected with 400
def test_find_by_invalid_status_returns_400():
    response = find_by_status("not_a_real_status")
    assert response.status_code == 400


# Failure path: status is a required parameter
def test_find_without_status_returns_400():
    response = requests.get(f"{BASE_URL}/pet/findByStatus", timeout=30)
    assert response.status_code == 400