import pytest
import requests

BASE_URL = "https://petstore.swagger.io/v2"
VALID_STATUSES = ["available", "pending", "sold"]


def find_by_status(statuses):
    """Call GET /pet/findByStatus with one or more status values."""
    return requests.get(
        f"{BASE_URL}/pet/findByStatus",
        params={"status": statuses},  # a list is sent as repeated params (collectionFormat: multi)
        timeout=30,
    )


def test_find_available_pets_returns_only_available():
    # Main success path: the customer looks for available pets
    response = find_by_status("available")
    assert response.status_code == 200
    pets = response.json()
    assert isinstance(pets, list)
    assert len(pets) > 0
    assert all(pet["status"] == "available" for pet in pets)


@pytest.mark.parametrize("status", VALID_STATUSES)
def test_find_by_each_valid_status_matches_filter(status):
    # Every status value allowed by the specification returns pets with that status
    response = find_by_status(status)
    assert response.status_code == 200
    pets = response.json()
    assert isinstance(pets, list)
    assert all(pet["status"] == status for pet in pets)


def test_returned_pets_have_required_fields():
    # Pet schema requires name and photoUrls
    response = find_by_status("available")
    assert response.status_code == 200
    for pet in response.json():
        assert "name" in pet
        assert "photoUrls" in pet


def test_find_by_multiple_statuses_returns_only_those_statuses():
    # The status parameter accepts several values at once
    wanted = ["available", "pending"]
    response = find_by_status(wanted)
    assert response.status_code == 200
    pets = response.json()
    assert isinstance(pets, list)
    assert all(pet["status"] in wanted for pet in pets)


def test_invalid_status_returns_400():
    # Failure path: a value outside the enum must be rejected
    response = find_by_status("not-a-real-status")
    assert response.status_code == 400