import pytest
import requests

BASE_URL = "https://petstore.swagger.io/v2"
FIND_BY_STATUS_URL = f"{BASE_URL}/pet/findByStatus"
VALID_STATUSES = ["available", "pending", "sold"]


def find_pets_by_status(statuses):
    """Call GET /pet/findByStatus with one or more status values."""
    return requests.get(FIND_BY_STATUS_URL, params={"status": statuses}, timeout=30)


def test_find_available_pets_returns_only_available_pets():
    # Main path of the requirement: the customer looks for available pets
    response = find_pets_by_status(["available"])

    assert response.status_code == 200
    pets = response.json()
    assert isinstance(pets, list)
    assert len(pets) > 0
    for pet in pets:
        assert pet["status"] == "available"


def test_available_pets_have_required_fields():
    # The Pet schema requires "name" and "photoUrls"
    response = find_pets_by_status(["available"])

    assert response.status_code == 200
    pets = response.json()
    assert len(pets) > 0
    for pet in pets:
        assert "name" in pet
        assert isinstance(pet["photoUrls"], list)


@pytest.mark.parametrize("status", VALID_STATUSES)
def test_find_pets_for_each_valid_status(status):
    # Every status in the enum must return only pets with that status
    response = find_pets_by_status([status])

    assert response.status_code == 200
    pets = response.json()
    assert isinstance(pets, list)
    for pet in pets:
        assert pet["status"] == status


def test_find_pets_with_multiple_statuses():
    # Several status values can be sent at once (collectionFormat: multi)
    wanted = ["available", "pending"]
    response = find_pets_by_status(wanted)

    assert response.status_code == 200
    pets = response.json()
    assert isinstance(pets, list)
    assert len(pets) > 0
    for pet in pets:
        assert pet["status"] in wanted


def test_find_pets_with_invalid_status_returns_400():
    # Failure path: a value outside the enum is "Invalid status value"
    response = find_pets_by_status(["not_a_real_status"])

    assert response.status_code == 400