import pytest
import requests
from jsonschema import Draft202012Validator

# jsonschema is optional in this version; schema assertions below use
# explicit Python checks so the project has fewer dependencies.

pytestmark = pytest.mark.api


def create_booking(api_base_url, api_session, payload):
    return api_session.post(
        f"{api_base_url}/booking",
        json=payload,
        timeout=25,
    )


def test_api_create_booking(api_base_url, api_session, booking_payload):
    """API: Create booking with valid data."""
    response = create_booking(api_base_url, api_session, booking_payload)
    assert response.status_code == 200, response.text
    body = response.json()
    assert isinstance(body.get("bookingid"), int)
    assert body["booking"]["firstname"] == booking_payload["firstname"]


def test_api_get_booking_by_id(api_base_url, api_session, booking_payload):
    """API: Retrieve a booking by its ID."""
    created = create_booking(api_base_url, api_session, booking_payload)
    assert created.status_code == 200, created.text
    booking_id = created.json()["bookingid"]

    response = api_session.get(
        f"{api_base_url}/booking/{booking_id}",
        timeout=25,
    )
    assert response.status_code == 200, response.text
    assert response.json()["lastname"] == booking_payload["lastname"]


def test_api_get_unknown_booking(api_base_url, api_session):
    """API: Unknown booking ID returns not found."""
    response = api_session.get(
        f"{api_base_url}/booking/999999999",
        timeout=25,
    )
    assert response.status_code == 404


def test_api_booking_response_structure(api_base_url, api_session, booking_payload):
    """API: Validate required JSON response fields and data types."""
    response = create_booking(api_base_url, api_session, booking_payload)
    assert response.status_code == 200, response.text
    booking = response.json()["booking"]

    assert isinstance(booking["firstname"], str)
    assert isinstance(booking["lastname"], str)
    assert isinstance(booking["totalprice"], (int, float))
    assert isinstance(booking["depositpaid"], bool)
    assert isinstance(booking["bookingdates"]["checkin"], str)
    assert isinstance(booking["bookingdates"]["checkout"], str)


def test_api_update_without_token_is_forbidden(
    api_base_url, api_session, booking_payload
):
    """API: Updating a booking without authentication is rejected."""
    created = create_booking(api_base_url, api_session, booking_payload)
    assert created.status_code == 200, created.text
    booking_id = created.json()["bookingid"]

    response = api_session.put(
        f"{api_base_url}/booking/{booking_id}",
        json=booking_payload,
        timeout=25,
    )
    assert response.status_code in (401, 403), response.text


def test_api_update_with_token(
    api_base_url, api_session, api_token, booking_payload
):
    """API: Authenticated user can update a booking."""
    created = create_booking(api_base_url, api_session, booking_payload)
    assert created.status_code == 200, created.text
    booking_id = created.json()["bookingid"]

    changed = {**booking_payload, "firstname": "UpdatedQA"}
    response = api_session.put(
        f"{api_base_url}/booking/{booking_id}",
        json=changed,
        headers={"Cookie": f"token={api_token}"},
        timeout=25,
    )
    assert response.status_code == 200, response.text
    assert response.json()["firstname"] == "UpdatedQA"


def test_api_delete_booking(
    api_base_url, api_session, api_token, booking_payload
):
    """API: Authenticated user can delete a booking."""
    created = create_booking(api_base_url, api_session, booking_payload)
    assert created.status_code == 200, created.text
    booking_id = created.json()["bookingid"]

    deleted = api_session.delete(
        f"{api_base_url}/booking/{booking_id}",
        headers={"Cookie": f"token={api_token}"},
        timeout=25,
    )
    assert deleted.status_code in (200, 201), deleted.text

    verify = api_session.get(
        f"{api_base_url}/booking/{booking_id}",
        timeout=25,
    )
    assert verify.status_code == 404
